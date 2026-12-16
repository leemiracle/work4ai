# Page: MinerU Overview

# MinerU Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/en/quick_start/index.md](docs/en/quick_start/index.md)
- [docs/en/reference/changelog.md](docs/en/reference/changelog.md)
- [docs/en/usage/index.md](docs/en/usage/index.md)
- [docs/images/flowchart_en.png](docs/images/flowchart_en.png)
- [docs/images/flowchart_zh_cn.png](docs/images/flowchart_zh_cn.png)
- [docs/images/project_panorama_en.png](docs/images/project_panorama_en.png)
- [docs/images/project_panorama_zh_cn.png](docs/images/project_panorama_zh_cn.png)
- [docs/next/architecture.md](docs/next/architecture.md)
- [docs/next/cli/mineru-kit-parse.md](docs/next/cli/mineru-kit-parse.md)
- [docs/next/cli/mineru-parse.md](docs/next/cli/mineru-parse.md)
- [docs/next/decisions/0016-mineru-kit-parse-command.md](docs/next/decisions/0016-mineru-kit-parse-command.md)
- [docs/next/glossary.md](docs/next/glossary.md)
- [docs/next/sdk/parser.md](docs/next/sdk/parser.md)
- [docs/next/sdk/tiers-errors.md](docs/next/sdk/tiers-errors.md)
- [docs/next/workflows.md](docs/next/workflows.md)
- [docs/zh/index.md](docs/zh/index.md)
- [docs/zh/quick_start/index.md](docs/zh/quick_start/index.md)
- [docs/zh/reference/changelog.md](docs/zh/reference/changelog.md)
- [docs/zh/usage/index.md](docs/zh/usage/index.md)
- [mineru/version.py](mineru/version.py)
- [mkdocs.yml](mkdocs.yml)
- [skills/mineru/SKILL.md](skills/mineru/SKILL.md)

</details>



MinerU 4.x is a comprehensive document parsing toolkit and stateful document library designed to convert complex documents—including PDFs, scanned images, Office files (`.doc`/`.docx`, `.ppt`/`.pptx`, `.xls`/`.xlsx`), EPUBs, HTML, OFD, and CSV—into structured Markdown and JSON formats [README.md:3-3](), [README_zh-CN.md:3-3](). It is optimized for Large Language Model (LLM) training, Retrieval-Augmented Generation (RAG) pipelines, and intelligent agent reading by preserving multi-column layouts, mathematical formulas (`LaTeX`), and hierarchical tables [README.md:3-3](), [README_zh-CN.md:3-3]().

Sources: [README.md:3-3](), [README_zh-CN.md:3-3]()

---

## Core Architecture & Subsystem Split

MinerU 4.x cleanly separates stateless execution tools from stateful document management through two primary package namespaces [docs/next/architecture.md:6-25]():

1.  **`mineru-kit` (Stateless Toolkit)**: Provides standalone CLI commands (`mineru-kit parse`, `mineru-kit api-server`, `mineru-kit webui`), multi-worker routing (`mineru-router`), and VLM serving endpoints [docs/en/quick_start/index.md:39-43](), [docs/zh/quick_start/index.md:40-44](). This toolkit is designed for one-off parsing tasks or integration into other systems without persistent local state.
2.  **`mineru` (Stateful Document Library / Doclib)**: A persistent local service backed by FastAPI and SQLite (WAL mode) with FTS5 search, responsible for file ingestion, `sha256`-based deduplication, background parse workers, and progressive reading locators [docs/next/architecture.md:18-43](). The doclib maintains a cache of parsed documents, enabling efficient search and retrieval [docs/en/quick_start/index.md:62-64](), [docs/zh/quick_start/index.md:63-65]().

### Subsystem and Code Entity Mapping

Title: "Doclib and CLI Architecture Mapping"

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CLI["User_CLI_Command"]
        KIT["Stateless_Toolkit_Command"]
        ROUTER["Multi_Worker_Router"]
    end

    subgraph "Code_Entity_Space"
        CLI_MAIN["mineru.cli.main:main"]
        KIT_MAIN["mineru.kit.main:main"]
        ROUTER_MAIN["mineru.kit.router.cli:main"]
        SERVER["mineru.doclib.server"]
        PARSESVC["mineru.doclib.services.parse_svc:ParseService"]
        PARSER["mineru.parser.mineru_parser:MinerUParser"]
    end

    CLI --> CLI_MAIN
    KIT --> KIT_MAIN
    ROUTER --> ROUTER_MAIN
    CLI_MAIN --> SERVER
    SERVER --> PARSESVC
    KIT_MAIN --> PARSER
    ROUTER_MAIN --> PARSER
```
Sources: [docs/next/architecture.md:18-43](), [docs/en/quick_start/index.md:62-64](), [docs/zh/quick_start/index.md:63-65]()

---

## The DocVortex Boundary & Parsing Pipeline

Native document parsing, layout classification, and deterministic post-processing are delegated to the independent `docvortex` dependency package [docs/next/architecture.md:6-10](), [docs/en/reference/changelog.md:9](), [docs/zh/reference/changelog.md:9](). This boundary ensures that core document structure extraction is handled by a specialized, robust library. MinerU retains application orchestration, model inference routines, table/formula recognition, and LLM-aided refinement, building directly on top of DocVortex's foundational capabilities [docs/next/architecture.md:6-10]().

### Parsing Pipeline Code Entity Mapping

Title: "Parsing Subsystem Code Entity Mapping"

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        RAW["Raw_Document_Bytes"]
        PROC["Document_Analysis"]
        POST["Post_Processing"]
        RES["Parse_Result"]
    end

    subgraph "Code_Entity_Space"
        Bytes["bytes"]
        ANALYZE["mineru.backend.analyze:doc_analyze"]
        BACKEND["mineru.backend.analysis.pdf.pipeline"]
        POSTPROC["mineru.backend.postprocess"]
        PARSER["mineru.parser.mineru_parser:MinerUParser"]
        RESULT["mineru.parser.base:ParseResult"]
    end

    RAW --> Bytes
    Bytes --> ANALYZE
    ANALYZE --> BACKEND
    BACKEND --> POSTPROC
    POSTPROC --> PARSER
    PARSER --> RESULT
```
Sources: [docs/next/architecture.md:6-15](), [docs/en/reference/changelog.md:9](), [docs/zh/reference/changelog.md:9]()

---

## Quality Tiers & Engine Selection

MinerU provides four quality tiers (`flash`, `basic`, `standard`, and `advanced`) to balance execution speed, resource consumption, and extraction accuracy [docs/en/reference/changelog.md:38](), [docs/zh/reference/changelog.md:38]():
-   **`flash`**: Fast preview and index extraction using native text layers or rule-based parsers without heavy ML models [docs/en/reference/changelog.md:45](), [docs/zh/reference/changelog.md:45]().
-   **`basic`**: Standard OCR and model-assisted text extraction [docs/en/reference/changelog.md:38](), [docs/zh/reference/changelog.md:38]().
-   **`standard` / `advanced`**: Deep layout analysis, Vision-Language Model (VLM) integration, mathematical formula recognition (MFD/MFR), and high-fidelity table recovery [docs/en/reference/changelog.md:38](), [docs/zh/reference/changelog.md:38]().

For details on configuring small backends (ONNX vs Torch) and VLM engines (`vLLM`, `LMDeploy`, `llama.cpp`, `MLX`), see **[Quality Tiers & Engine Selection](#1.3)** [docs/en/reference/changelog.md:41](), [docs/zh/reference/changelog.md:41]().

Sources: [docs/en/reference/changelog.md:38](), [docs/zh/reference/changelog.md:38](), [docs/en/reference/changelog.md:41](), [docs/zh/reference/changelog.md:41](), [docs/en/reference/changelog.md:45](), [docs/zh/reference/changelog.md:45]()

---

## Child Pages

For more in-depth exploration of MinerU's subsystems, refer to the following child pages:

-   **[Getting Started & Installation](#1.1)** — Install MinerU via `uv` or `pip`, download model weights with `mineru-kit models download`, verify installations, and run a first parse [docs/en/quick_start/index.md:5-94](), [docs/zh/quick_start/index.md:5-94]().
-   **[Configuration Reference](#1.2)** — Reference for `MINERU_HOME`, `mineru.template.json`, config schemas and defaults, `mineru config set` keys, and model source selection [docs/next/architecture.md:43-48]().
-   **[Quality Tiers & Engine Selection](#1.3)** — Detailed explanation of quality tiers, effort levels, small model backends (ONNX vs Torch), VLM engines, and device/runtime selection logic [docs/en/usage/index.md:7](), [docs/zh/usage/index.md:7]().

Sources: [docs/en/quick_start/index.md:5-94](), [docs/zh/quick_start/index.md:5-94](), [docs/next/architecture.md:43-48](), [docs/en/usage/index.md:7](), [docs/zh/usage/index.md:7]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/faq/index.md](docs/en/faq/index.md)
- [docs/en/quick_start/extension_modules.md](docs/en/quick_start/extension_modules.md)
- [docs/en/reference/output_files.md](docs/en/reference/output_files.md)
- [docs/en/usage/cli_tools.md](docs/en/usage/cli_tools.md)
- [docs/en/usage/model_source.md](docs/en/usage/model_source.md)
- [docs/en/usage/quick_usage.md](docs/en/usage/quick_usage.md)
- [docs/next/api/router.md](docs/next/api/router.md)
- [docs/next/cli/mineru-kit-models.md](docs/next/cli/mineru-kit-models.md)
- [docs/next/decisions/0025-model-download-local-dir.md](docs/next/decisions/0025-model-download-local-dir.md)
- [docs/zh/faq/index.md](docs/zh/faq/index.md)
- [docs/zh/quick_start/extension_modules.md](docs/zh/quick_start/extension_modules.md)
- [docs/zh/reference/output_files.md](docs/zh/reference/output_files.md)
- [docs/zh/usage/cli_tools.md](docs/zh/usage/cli_tools.md)
- [docs/zh/usage/model_source.md](docs/zh/usage/model_source.md)
- [docs/zh/usage/quick_usage.md](docs/zh/usage/quick_usage.md)
- [mineru/kit/router/admin.py](mineru/kit/router/admin.py)
- [mineru/model/_download_manifest.py](mineru/model/_download_manifest.py)
- [mineru/model/_manifest_upgrade.py](mineru/model/_manifest_upgrade.py)
- [mineru/model/download.py](mineru/model/download.py)
- [pyproject.toml](pyproject.toml)
- [tests/unittest/test_model_file_manifest.py](tests/unittest/test_model_file_manifest.py)
- [tests/unittest/test_model_manifest_upgrade.py](tests/unittest/test_model_manifest_upgrade.py)
- [tests/unittest/test_model_readiness.py](tests/unittest/test_model_readiness.py)
- [tests/unittest/test_models_download_utils.py](tests/unittest/test_models_download_utils.py)
- [tests/unittest/test_modelscope_revision.py](tests/unittest/test_modelscope_revision.py)

</details>



This page provides a comprehensive technical guide for installing MinerU 4.x, configuring and verifying its model assets, managing environment variables, and executing your first document parsing tasks using both the stateless `mineru-kit` toolkit and the stateful `mineru` document library [docs/en/quick_start/extension_modules.md:3-10](), [docs/en/usage/model_source.md:3-12]().

---

## 1. Installation & Package Extras

MinerU targets Python `>=3.11,<3.15` [pyproject.toml:12](). Dependency management is handled through modern packaging tools such as `uv` or `pip` [docs/en/quick_start/extension_modules.md:12-19](). The package architecture exposes modular optional dependencies (extras) to support lightweight ONNX/CPU execution, PyTorch-accelerated small models (`mineru[torch]`), and high-throughput production VLM serving (`mineru[full]`) [pyproject.toml:84-112](), [docs/en/quick_start/extension_modules.md:5-10]().

### Package Distribution Extras

| Extra Flag | Included Capabilities | Target Runtime Scenarios |
| :--- | :--- | :--- |
| **Base Package** (`mineru`) | ONNX runtimes, `llama.cpp` integration via `mineru-llama-cpp`, WebUI via Gradio 6, SDK/API clients [pyproject.toml:40-82](). | Native documents, CPU-based small models, or connecting to an existing inference endpoint [docs/en/quick_start/extension_modules.md:7](). |
| **Torch Extras** (`mineru[torch]`) | Base package plus `torch>=2.7.0,<3`, `torchvision`, `transformers>=5.10.1,<6`, `accelerate`, and `safetensors` [pyproject.toml:97-103](). | Environments using PyTorch-based small model backends with independently configured VLM engines [docs/en/quick_start/extension_modules.md:8](). |
| **Full Extras** (`mineru[full]`) | Torch extras plus Linux `vllm>=0.19.1,<0.31.0` or Windows `lmdeploy>=0.17.0,<0.19` [pyproject.toml:104-109](). | High-throughput production serving on supported hardware accelerators [docs/en/quick_start/extension_modules.md:9](). |

```bash
# Recommended installation flow using uv
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -U "mineru[torch]>=4.0,<5"
```

Title: "Installation to Runtime Initialization Bridge"
```mermaid
graph TD
    subgraph Natural_Language_Space
        UserRequest["UserCommand"]
        TargetPlatform["AppleSiliconOrLinuxOrWindows"]
    end

    subgraph Code_Entity_Space
        PyProject["pyproject.toml"]
        BaseReq["mineruBasePackage"]
        TorchExtra["mineru[torch]Extra"]
        FullExtra["mineru[full]Extra"]
    end

    subgraph Runtime_Artifacts
        ONNXEngine["onnxruntime"]
        TorchEngine["torch>=2.7.0+transformers>=5.10.1"]
        VLMServer["vllmOrLmdeployEngine"]
    end

    UserRequest --> TargetPlatform
    TargetPlatform --> PyProject
    PyProject --> BaseReq
    PyProject --> TorchExtra
    PyProject --> FullExtra
    BaseReq --> ONNXEngine
    TorchExtra --> TorchEngine
    FullExtra --> VLMServer
```
Sources: [pyproject.toml:40-112](), [docs/en/quick_start/extension_modules.md:1-33]()

---

## 2. Model Weights Download, Verification & Source Resolution

MinerU 4.0 configures small-model backends independently from VLM engines [docs/en/usage/model_source.md:3-12](). Model metadata, repository structures, and download rules are centralized in the model registry and managed via `mineru-kit models` commands [docs/next/cli/mineru-kit-models.md:1-20]().

### Model Management CLI Commands

```bash
# Download model weights for a specific deployment tier
mineru-kit models download --tier standard --source huggingface

# Verify key repository paths and completion markers
mineru-kit models verify --tier standard

# Display effective configuration, model sources, and readiness status
mineru-kit models show
```

The underlying code execution flow relies on model download utilities interacting with `download_model_repo` and `verify_model_repo` to materialize weights under `config.model.base_dir` [tests/unittest/test_models_download_utils.py:48-151]().

Title: "Model Subsystem Execution Architecture"
```mermaid
graph TD
    subgraph Natural_Language_Space
        CLICommand["mineru-kit models download"]
        VerifyCmd["mineru-kit models verify"]
    end

    subgraph Code_Entity_Space
        DownloadCmd["mineru.model.download:download_model_repo"]
        VerifyRepo["mineru.model.download:verify_model_repo"]
        ModelRepoRegistry["mineru.model.registry:ModelRepo"]
    end

    subgraph Storage_Space
        BaseDir["config.model.base_dir"]
        MarkerFile[".mineru_complete"]
    end

    CLICommand --> DownloadCmd
    VerifyCmd --> VerifyRepo
    DownloadCmd -->|SnapshotDownload| BaseDir
    DownloadCmd -->|TouchMarker| MarkerFile
    VerifyRepo --> ModelRepoRegistry
    VerifyRepo -->|CheckPaths| BaseDir
```
Sources: [docs/next/cli/mineru-kit-models.md:1-180](), [tests/unittest/test_models_download_utils.py:48-151]()

---

## 3. Configuration & Environment Variables

MinerU stores runtime settings, configurations, and document library caches under `$MINERU_HOME` (defaulting to `~/.mineru`) [docs/en/usage/model_source.md:3-12](). Custom settings can be provided via `$MINERU_HOME/config.yaml` or an explicit path specified by `$MINERU_CONFIG` [docs/en/usage/model_source.md:3]().

### Key Configuration Parameters & Environment Variables

| Configuration Key / Env Var | Default Value | Technical Purpose |
| :--- | :--- | :--- |
| `MINERU_HOME` | `~/.mineru` | Root directory for configuration files, models, and document library databases [docs/en/usage/model_source.md:3](). |
| `MINERU_CONFIG` | `$MINERU_HOME/config.yaml` | Explicit path override for the YAML configuration file [docs/en/usage/model_source.md:3](). |
| `MINERU_MODEL_SOURCE` / `model.source` | `auto` | Model retrieval strategy (`huggingface`, `modelscope`, `local`, or `auto`) [docs/en/usage/model_source.md:16](). |
| `MINERU_MODEL_SMALL_BACKEND` / `model.small_backend` | `auto` | Small model inference backend (`auto`, `onnx`, or `torch`) [docs/en/usage/model_source.md:9](). |
| `MINERU_MODEL_VLM_ENGINE` / `model.vlm.engine` | `auto` | Local VLM inference engine (`auto`, `llama-cpp`, `vllm`, `lmdeploy`, or `mlx`) [docs/en/usage/model_source.md:11,76](). |

Sources: [docs/en/usage/model_source.md:3-82]()

---

## 4. Running Your First Parse & Troubleshooting

MinerU provides two distinct entrypoint interfaces for parsing documents:
1. **Stateless Toolkit (`mineru-kit parse`)**: Direct file-to-file batch conversion without a local database or caching layer [docs/en/usage/model_source.md:20]().
2. **Stateful Document Library (`mineru parse`)**: Managed ingestion, SHA256-based caching, background task queues, and token-budgeted pagination [docs/en/usage/cli_tools.md:13-28]().

### Stateless Parsing Example

```bash
# Convert a PDF using the standard tier and local VLM engine
mineru-kit parse document.pdf -o document.md --tier standard

# Fast native text extraction without heavy inference models
mineru-kit parse document.pdf -o document.md --tier flash
```

### Troubleshooting Common Installation Issues

- **WSL2 Ubuntu 22.04 `libGL.so.1` Error**: If you encounter `ImportError: libGL.so.1: cannot open shared object file: No such file or directory`, install Mesa OpenGL support:
  ```bash
  sudo apt-get install libgl1-mesa-glx
  ```
- **Windows CUDA Acceleration**: Verify hardware acceleration using `mineru-kit hardware info --json` [docs/en/usage/cli_tools.md:83-88](). Ensure compatible PyTorch wheels and driver versions are active in your virtual environment.

Sources: [docs/en/usage/cli_tools.md:13-88](), [docs/en/usage/model_source.md:20-62]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/next/config.md](docs/next/config.md)
- [docs/next/decisions/0019-mineru-kit-models-command.md](docs/next/decisions/0019-mineru-kit-models-command.md)
- [mineru.template.json](mineru.template.json)
- [mineru/cli/commands/cleanup.py](mineru/cli/commands/cleanup.py)
- [mineru/cli/commands/config.py](mineru/cli/commands/config.py)
- [mineru/cli/commands/forget.py](mineru/cli/commands/forget.py)
- [mineru/cli/commands/invalidate.py](mineru/cli/commands/invalidate.py)
- [mineru/cli/commands/list_resources.py](mineru/cli/commands/list_resources.py)
- [mineru/cli/commands/scan.py](mineru/cli/commands/scan.py)
- [mineru/cli/commands/show.py](mineru/cli/commands/show.py)
- [mineru/cli/commands/telemetry.py](mineru/cli/commands/telemetry.py)
- [mineru/cli/commands/watch.py](mineru/cli/commands/watch.py)
- [mineru/cli/path_utils.py](mineru/cli/path_utils.py)
- [mineru/config.py](mineru/config.py)
- [mineru/doclib/utils/path_utils.py](mineru/doclib/utils/path_utils.py)
- [tests/unittest/test_doclib_config.py](tests/unittest/test_doclib_config.py)

</details>



This page provides a comprehensive technical reference for MinerU's configuration system, detailing the bootstrap environment (`MINERU_HOME`), file-based configuration (`config.yaml`), template files (`mineru.template.json`), the runtime configuration module (`mineru/config.py`), document library configuration schema and defaults, `mineru config set` keys, environment variables, and model source selection mechanics.

## Configuration Architecture & Bootstrap

MinerU uses a two-stage configuration approach separating pre-startup static configurations from dynamic runtime settings [docs/next/config.md:19-23](). 

- **Pre-startup configuration**: Must be known before the document library server initializes, sourced from files (`config.yaml`) or built-in defaults [docs/next/config.md:21]() via `_resolve_config_file()` [mineru/config.py:114-131]() and `_load_config()` [mineru/config.py:105-111]().
- **Runtime configuration**: Managed dynamically via SQLite tables (`config`, `watches`, `exclude_rules`, `parsing_rules`) after the doclib server starts [docs/next/config.md:22-23]().

The bootstrap root is determined by `_mineru_home()`, which reads `MINERU_HOME` (defaulting to `~/.mineru`) [mineru/config.py:40-45](). Environment variable interpolation (`${VAR:-default}`) is handled recursively by `_interpolate_env()` [mineru/config.py:94-102]() and `_substitute()` [mineru/config.py:85-92](). Overrides are collected via `_collect_env_overrides()` using greedy path matching [mineru/config.py:160-180]().

Title: "Configuration Resolution and Interpolation Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Home["MINERU_HOME Environment Variable"]
        NL_Config["MINERU_CONFIG Override Path"]
        NL_Template["Template Configuration File mineru.template.json"]
        NL_UserFile["User config.yaml in MINERU_HOME"]
    end

    subgraph "Code_Entity_Space"
        HomeFunc["_mineru_home()"]
        ResolveFunc["_resolve_config_file()"]
        LoadFunc["_load_config()"]
        InterpolateFunc["_interpolate_env()"]
        ConfigModel["Config BaseModel"]
    end

    NL_Home --> HomeFunc
    HomeFunc --> ResolveFunc
    NL_Config --> ResolveFunc
    ResolveFunc --> LoadFunc
    NL_Template -.-> LoadFunc
    NL_UserFile --> LoadFunc
    LoadFunc --> InterpolateFunc
    InterpolateFunc --> ConfigModel
```
Sources: [mineru/config.py:38-128](), [docs/next/config.md:11-26]()

---

## `MINERU_HOME` and File Layout

The `MINERU_HOME` environment variable defines the base working directory for persistent data, configs, and logs [docs/next/config.md:26-29]().

| Directory / File | Default Path | Purpose |
| :--- | :--- | :--- |
| `MINERU_HOME` | `~/.mineru` | Root state and configuration directory [docs/next/config.md:26-26]() |
| Configuration file | `$MINERU_HOME/config.yaml` | Main startup configuration file [docs/next/config.md:27-27]() |
| Template file | `mineru.template.json` | JSON configuration template [mineru.template.json:1-18]() |
| Data directory | `$MINERU_HOME/doclib` | SQLite store, parsed artifacts, and temporary files [docs/next/config.md:28-28]() |
| Logs directory | `$MINERU_HOME/logs` | Application (`doclib.log`), access, and subprocess logs [docs/next/config.md:177-181]() |

The resolution helpers `_mineru_home()` and `_default_path()` construct these filesystem paths dynamically [mineru/config.py:40-48]().

Sources: [mineru/config.py:40-48](), [mineru.template.json:1-18](), [docs/next/config.md:26-29](), [docs/next/config.md:177-181]()

---

## Configuration Files, YAML Schema & Defaults

The effective configuration is modeled via Pydantic `BaseModel` classes in `mineru/config.py` [mineru/config.py:21](). It encompasses logging (`LogConfig`), document library settings (`DoclibConfig`), model deployment configurations (`ModelConfig`), VLM settings (`VlmConfig`), and LLM-aided features (`LLMAidedConfig`).

Title: "Environment Override and Pydantic Config Validation"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_EnvVars["Environment Variables MINERU_*"]
        NL_YamlConfig["Parsed YAML Config Dict"]
    end

    subgraph "Code_Entity_Space"
        CollectEnv["_collect_env_overrides()"]
        CollectPath["_collect_path()"]
        DeepMerge["_deep_merge()"]
        ConfigRoot["Config BaseModel"]
    end

    NL_EnvVars --> CollectEnv
    CollectEnv --> CollectPath
    NL_YamlConfig --> DeepMerge
    CollectEnv --> DeepMerge
    DeepMerge --> ConfigRoot
```
Sources: [mineru/config.py:21-200](), [tests/unittest/test_doclib_config.py:76-120]()

---

## Doclib Config Schema and Defaults

Pre-startup configuration defines parameters required before the document library server initializes its SQLite state [docs/next/config.md:156-162]().

| Group | Field | Default Value | Description |
| :--- | :--- | :--- | :--- |
| Global Log | `log.level` | `info` | Loguru default stderr sink level; overridable via `MINERU_LOG_LEVEL` [docs/next/config.md:149-153]() |
| UDS | `doclib.uds.enabled` | `auto` | `auto` / `true` / `false`; enables UDS if runtime supports it [docs/next/config.md:167-168]() |
| UDS | `doclib.uds.path` | `~/.mineru/doclib.sock` | Communication socket path [docs/next/config.md:169-169]() |
| TCP | `doclib.tcp.enabled` | `auto` | Fallback TCP transport configuration [docs/next/config.md:171-171]() |
| TCP | `doclib.tcp.host` | `127.0.0.1` | TCP binding host [docs/next/config.md:171-172]() |
| TCP | `doclib.tcp.port` | `15980` | TCP binding port [docs/next/config.md:171-173]() |
| Doclib SQLite | `doclib.sqlite.busy_timeout_ms` | `5000` | SQLite busy timeout milliseconds [tests/unittest/test_doclib_config.py:91-91]() |
| Doclib Scan | `doclib.scan_interval_sec` | `300` | Watch directory scan interval in seconds [tests/unittest/test_doclib_config.py:81-81]() |

Sources: [docs/next/config.md:156-182](), [tests/unittest/test_doclib_config.py:76-120]()

---

## Environment Variables and Greedy Override Resolution

Environment variables prefixed with `MINERU_` override corresponding fields in the `Config` Pydantic model [mineru/config.py:160-180](). The `_collect_env_overrides()` function inspects `os.environ` and uses `_collect_path()` for greedy string matching against field names [mineru/config.py:133-148]().

### Key Environment Variables

| Environment Variable | Target Field / Purpose |
| :--- | :--- |
| `MINERU_HOME` | Overrides root configuration directory `_mineru_home()` [mineru/config.py:40-45]() |
| `MINERU_CONFIG` | Overrides explicit path to configuration file `_resolve_config_file()` [mineru/config.py:114-121]() |
| `MINERU_MODEL_SOURCE` | Sets model provider source (`auto`, `huggingface`, `modelscope`, `local`) [docs/next/config.md:33-33]() |
| `MINERU_MODEL_SMALL_BACKEND` | Forces small model runtime backend (`torch`, `onnx`, `auto`) |
| `MINERU_MODEL_VLM_ENGINE` | Selects VLM inference engine (`llama-cpp`, `vllm`, `lmdeploy`, `mlx`, `auto`) |
| `MINERU_LOG_LEVEL` | Overrides global log level (`trace`, `debug`, `info`, `warning`, `error`, `critical`) [docs/next/config.md:149-153]() |

Sources: [mineru/config.py:40-148](), [docs/next/config.md:149-153]()

---

## Remote VLM and LLM-Aided Configuration

MinerU defines specific structures for remote service integrations in `config.yaml` [docs/next/config.md:47-62]().

### Remote VLM Services (`model.vlm`)
The `model.vlm` block configures the OpenAI-compatible remote VLM inference service (`VlmConfig`) used by Standard and Advanced tiers [docs/next/config.md:57-70]().

| Field | Default | Purpose |
| --- | --- | --- |
| `model.vlm.server_url` | (unset) | Remote VLM endpoint URL (must be HTTP/HTTPS without credentials, query, or fragment) |
| `model.vlm.api_key` | (unset) | Bearer token for remote VLM service |
| `model.vlm.model` | (unset) | Target model name requested from remote service |
| `model.vlm.http_timeout` | `600` | Per-request timeout in seconds |
| `model.vlm.max_concurrency` | `100` | Maximum concurrent VLM requests |

Sources: [docs/next/config.md:57-80]()

### LLM-Aided Post-Processing (`llm_aided`)
The `llm_aided` configuration block (`LLMAidedConfig`) manages optional LLM-assisted features such as `title_leveling` and `cross_page_table_cell_merge` [docs/next/config.md:119-128](). Both features are disabled by default [tests/unittest/test_doclib_config.py:172-178]().

```yaml
llm_aided:
  api_key: ${MINERU_LLM_API_KEY:-}
  base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
  model: qwen3.5-plus
  enable_thinking: false
  max_concurrency: 16
  features:
    title_leveling: false
    cross_page_table_cell_merge: false
```
Sources: [docs/next/config.md:116-138](), [tests/unittest/test_doclib_config.py:172-178]()

---

## Model Source Selection and Management

Model weight acquisition relies on `model.source` (`auto`, `huggingface`, `modelscope`, `local`) [mineru/config.py:33-33]().
- `auto`: Probes connectivity; falls back to ModelScope if Hugging Face is unreachable.
- `local`: Enforces offline execution, failing if required assets are missing without triggering downloads.

Management of local weights is performed via the `mineru-kit models` command group (`download`, `verify`, `show`).

Sources: [mineru/config.py:33-33]()

---

## CLI Configuration Management (`mineru config`)

Runtime configuration and exclusion/parsing rules can be manipulated via the `mineru config` CLI command group defined in `mineru/cli/commands/config.py` [mineru/cli/commands/config.py:30-36]().
- `mineru config show`: Displays effective configuration values and their sources via `_client().get_config()` [mineru/cli/commands/config.py:39-44]().
- `mineru config get <key>`: Queries a specific configuration key via `_client().get_config_key(key)` [mineru/cli/commands/config.py:46-54]().
- `mineru config set <key> <value>`: Sets a persistent runtime configuration override via `_client().set_config()` [mineru/cli/commands/config.py:56-64]().
- `mineru config unset <key>`: Removes an override and reverts to defaults via `_client().unset_config(key)` [mineru/cli/commands/config.py:66-71]().
- `mineru config exclude-rules` & `mineru config parsing-rules`: Manage file filtering and rule-based parsing tiers via subcommands `add`, `list`, and `remove` [mineru/cli/commands/config.py:32-142]().

Sources: [mineru/cli/commands/config.py:30-142]()

---

# Page: Quality Tiers & Engine Selection

# Quality Tiers & Engine Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/usage/tiers.md](docs/en/usage/tiers.md)
- [docs/next/cli/mineru-kit-api-server.md](docs/next/cli/mineru-kit-api-server.md)
- [docs/next/cli/mineru-kit-hardware.md](docs/next/cli/mineru-kit-hardware.md)
- [docs/next/decisions/0017-mineru-kit-api-server-command.md](docs/next/decisions/0017-mineru-kit-api-server-command.md)
- [docs/next/onnx-device.md](docs/next/onnx-device.md)
- [docs/next/tiers.md](docs/next/tiers.md)
- [docs/zh/usage/tiers.md](docs/zh/usage/tiers.md)
- [mineru/doclib/rows.py](mineru/doclib/rows.py)
- [mineru/model/mfr/pp_formulanet/predict_formula.py](mineru/model/mfr/pp_formulanet/predict_formula.py)
- [mineru/model/runtime/memory.py](mineru/model/runtime/memory.py)
- [mineru/model/runtime/onnx_calibration.py](mineru/model/runtime/onnx_calibration.py)
- [mineru/model/runtime/tier_recommendation.py](mineru/model/runtime/tier_recommendation.py)
- [mineru/model/vlm/selector.py](mineru/model/vlm/selector.py)
- [scripts/benchmark_onnx_selection.py](scripts/benchmark_onnx_selection.py)
- [scripts/check_transformers5_dependencies.py](scripts/check_transformers5_dependencies.py)
- [tests/unittest/test_dependency_compatibility_check.py](tests/unittest/test_dependency_compatibility_check.py)
- [tests/unittest/test_gpu_policy.py](tests/unittest/test_gpu_policy.py)
- [tests/unittest/test_hardware_recommendation.py](tests/unittest/test_hardware_recommendation.py)
- [tests/unittest/test_model_backend_selection.py](tests/unittest/test_model_backend_selection.py)
- [tests/unittest/test_onnx_calibration.py](tests/unittest/test_onnx_calibration.py)
- [tests/unittest/test_tier_recommendation.py](tests/unittest/test_tier_recommendation.py)

</details>



## Purpose & Scope

This page documents the technical implementation and design of MinerU 4.x quality tiers (`flash`, `basic`, `standard`, `advanced`), their translation into internal hybrid parsing effort levels [docs/next/tiers.md:1-12](), canonical constants defined in centralized types, automated hardware recommendation logic (`mineru/model/runtime/tier_recommendation.py`) [mineru/model/runtime/tier_recommendation.py:20-150](), small model backends (`onnx` vs. `torch`), ONNX device policies and performance calibration caches (`mineru/model/runtime/onnx_calibration_cache.py`), Vision-Language Model (VLM) engines and runtime caching (`mineru/model/vlm/runtime.py`) [mineru/model/vlm/runtime.py:33-118](), and preflight validations.

Sources: `docs/next/tiers.md:1-12`, `mineru/model/runtime/tier_recommendation.py:20-150`, `mineru/model/vlm/runtime.py:33-118`

---

## Quality Tiers, Effort Mapping & Default Selections

MinerU exposes four user-facing quality tiers. Except for `flash` (which executes lightweight rule-based text/format extraction), the `basic`, `standard`, and `advanced` tiers route documents through the Hybrid backend, parameterized by internal effort levels (`medium`, `high`, and `xhigh` respectively) [docs/next/tiers.md:6-12]().

| Public Tier | Display Name | Hybrid Effort | Core Characteristics |
| :--- | :--- | :--- | :--- |
| `flash` | Flash (极速解析) | `flash` | Native PDF text / document parsing; Flash OCR for scans and images. Suitable for native text documents, bulk watch tasks, and non-PDF native formats [docs/zh/usage/tiers.md:9](). |
| `basic` | Basic (基础解析) | `medium` | Small model inference (ONNX or Torch); no local VLM required [docs/zh/usage/tiers.md:10](). |
| `standard` | Standard (标准解析) | `high` | Small models + VLM for complex layouts and high-quality parsing [docs/zh/usage/tiers.md:11](). |
| `advanced` | Advanced (高级解析) | `xhigh` | Reuses Standard models and runtime, with increased inference computation for more demanding quality requirements [docs/zh/usage/tiers.md:12](). |

### Default Selection Across Entrypoints

Different invocation entrypoints apply distinct default tier resolution rules:

- **Direct Python `parse()` / `MinerUParser`**: Defaults to `standard`; does not accept `tier=None` or `auto`. Native formats output flash/txt data [docs/next/tiers.md:27-28]().
- **Local `mineru-kit parse`**: Defaults to `standard` for PDFs/images. Native single files default to `flash`; batch processing normalizes native files to `flash` [docs/next/tiers.md:29]().
- **Tasks, HTTP SDK, and file-parse**: Resolves via preference chain `standard` → `basic` → `flash` → `advanced`. If only `advanced` is open, it selects `advanced` [docs/next/tiers.md:30]().
- **Doclib Ingestion**: Prefers `standard` then `basic` for PDFs/images; cached reads inspect available results in `advanced` → `standard` → `basic` order without triggering new parses [docs/next/tiers.md:32-33]().

### Diagram: Natural Language Tier to Code Entities

```mermaid
graph TD
    UserReq[""PublicQualityTier:flash/basic/standard/advanced""] --> TierPy[""mineru/types.py: Tier Enum""]
    TierPy --> EffortMap[""mineru/parser/tier.py: effort_for_tier()""]
    EffortMap --> ResolveOpts[""mineru/parser/tier.py: resolve_runtime_options()""]
    ResolveOpts --> RuntimeOpts[""mineru/parser/tier.py: ParserRuntimeOptions""]
    RuntimeOpts --> HybridEngine[""HybridEngineExecution(tier, effort)""]
    ManagedTier[""mineru/model/runtime/tier_recommendation.py: recommend_tiers()""] --> ServerArgs[""mineru/model/runtime/tier_recommendation.py: TierRecommendation""]
```

Sources: `docs/next/tiers.md:1-36`, `mineru/model/runtime/tier_recommendation.py:30-150`, `docs/zh/usage/tiers.md:7-20`

---

## Small Model Backends: ONNX vs. Torch & Table Runtime

For layout detection, table recognition, and OCR pre-processing steps, MinerU supports two independent small model backends configured via `model.small_backend` (`onnx` vs `torch`) [docs/zh/usage/tiers.md:53-54]():

1.  **`onnx` Backend:**
    *   Relies strictly on `onnxruntime` sessions with specific execution provider constraints [docs/next/onnx-device.md:3-10]().
    *   Default choice for lightweight, CPU-bound, or base installations on Windows x64 and Linux x86_64 [docs/zh/usage/tiers.md:36-37]().
    *   Layout, OCR, and formula ONNX models execute with optimized thread configurations [mineru/model/runtime/cpu_threads.py]().

2.  **`torch` Backend:**
    *   Leverages PyTorch-native model execution [mineru/model/runtime/device.py]().
    *   Supports accelerated hardware backends including `cuda`, `mps` (Apple Silicon), and `xpu` [docs/zh/usage/tiers.md:35]().
    *   Initializers manage device placement for heavy PyTorch layers [mineru/model/runtime/hybrid.py]().

### Table Runtime & Hybrid Locks
Table recognition models coordinate OCR and structural inference under shared synchronization primitives (`LOCAL_MODEL_INFERENCE_LOCKS_ENABLED`, `LOCAL_MODEL_OCR_INFERENCE_LOCK`, etc.) defined in `mineru/model/runtime/hybrid.py` to prevent race conditions during multi-threaded execution [mineru/model/runtime/hybrid.py:32-148]().

Sources: `mineru/model/runtime/hybrid.py:32-187`, `docs/zh/usage/tiers.md:31-50`, `docs/next/onnx-device.md:3-10`

---

## ONNX Device Policy, Calibration & WebGPU/DML Runtimes

The configuration parameter `model.onnx_device` (`auto`/`cpu`/`gpu`) controls execution providers for ONNX small models [docs/next/onnx-device.md:3-10]():

- **Windows DirectML (`onnxruntime-directml`)**: Utilizes DXGI high-performance ordering, D3D12 UMA properties, and LUID matching. Configured discrete GPUs skip calibration; integrated or unknown GPUs undergo adaptive OCR recognition benchmarking [docs/next/onnx-device.md:31-41]().
- **Linux WebGPU (`onnxruntime-ep-webgpu`)**: Executes via Dawn and Vulkan (`VK_LOADER_VENDOR_ID_FILTER`). Linux Intel architectures are filtered via PCI ID prefix rules in `mineru.model.runtime.intel_gpu` (e.g., older Xe-LP families fall back to CPU, while Xe-HPG/Xe2/Xe3 are permitted to use GPU acceleration) [docs/next/onnx-device.md:43-75]().
- **Calibration Cache**: Benchmark measurements and runtime fingerprints are persisted to `<config>.onnx-calibration.json`. Stale records due to changed CPU thread counts, runtime version upgrades, or hardware swaps are automatically ignored [tests/unittest/test_tier_recommendation.py:110-156]().

Sources: `docs/next/onnx-device.md:1-116`, `mineru/model/runtime/onnx_calibration_cache.py:1-100`, `tests/unittest/test_tier_recommendation.py:98-156`

---

## VLM Engines & Model Asset Scope

For the `standard` and `advanced` tiers requiring Vision-Language Model inference, MinerU abstracts VLM execution through `ModelSingleton` in `mineru/model/vlm/runtime.py` across several backends [mineru/model/vlm/runtime.py:33-61]():

1.  **`llama-cpp-engine` (`mineru-llama-cpp`):** Handles GGUF-quantized weights containing both main model and multi-modal projector (`mmproj`) paths [mineru/model/vlm/runtime.py:157-175]().
2.  **`vllm-async-engine` / `vllm-engine`:** High-throughput asynchronous inference engine backed by native `AsyncVlmPredictor` [mineru/model/vlm/runtime.py:64-102]().
3.  **`lmdeploy-engine`:** High-performance engine utilizing dynamic backend selection based on compute capabilities and device types [mineru/model/vlm/engine_utils.py:70-91]().
4.  **`mlx-engine`:** Apple Silicon specialized acceleration backend.
5.  **`http-client`:** Delegates inference to a remote OpenAI-compatible or MinerU VLM server endpoint [docs/next/cli/mineru-kit-api-server.md:153-168]().

### Model Management Scope
Model installation and management via `mineru-kit models` scope their targets to the two model sets (`basic` and `standard`):
- `basic`: `PDF-Extract-Kit-1.0`
- `standard`: `PDF-Extract-Kit-1.0` and `MinerU2.5-Pro-2605-1.2B`

Advanced parsing explicitly reuses the Standard model set without downloading separate weights [docs/next/tiers.md:46-51]().

Sources: `mineru/model/vlm/runtime.py:33-175`, `mineru/model/vlm/engine_utils.py:70-91`, `docs/next/tiers.md:46-51`, `docs/next/cli/mineru-kit-api-server.md:153-168`

---

## Automatic Recommendation & Preflight Validation

API servers and CLI commands (`mineru-kit hardware detect`) evaluate environment constraints using `recommend_tiers()` in `mineru/model/runtime/tier_recommendation.py` [mineru/model/runtime/tier_recommendation.py:68-150]().

### Hardware-Based Tier Ceilings
- **GPU (Torch or ONNX Accelerated)**: Enables all four tiers (`flash`, `basic`, `standard`, `advanced`) [mineru/model/runtime/tier_recommendation.py:59-60]().
- **CPU (≥ 12 Effective Logical Cores)**: Enables up to `standard` (`flash`, `basic`, `standard`) [mineru/model/runtime/tier_recommendation.py:61-62]().
- **CPU (4–11 Effective Logical Cores)**: Enables up to `basic` (`flash`, `basic`) [mineru/model/runtime/tier_recommendation.py:63-64]().
- **CPU (< 4 Cores)**: Restricted to `flash` [mineru/model/runtime/tier_recommendation.py:65]().

These recommendations are shared across `mineru-kit api-server --tier auto`, `mineru-kit hardware detect`, and `mineru-kit webui` [docs/next/cli/mineru-kit-api-server.md:51]().

### Diagram: Engine & Device Resolution Flow

```mermaid
graph TD
    Start[""ConfigLoadOrCliRequest""] --> SmallBackendSelection[""mineru.model.runtime.tier_recommendation.recommend_tiers()""]
    SmallBackendSelection --> ResolveBackend[""mineru.model.runtime.device.resolve_small_model_backend()""]
    ResolveBackend -->|onnx| OnnxChoice[""mineru.model.runtime.onnx_device.resolve_onnx_device()""]
    ResolveBackend -->|torch| TorchChoice[""mineru.model.runtime.device.resolve_torch_device()""]
    OnnxChoice --> CalibInspection[""mineru.model.runtime.onnx_calibration_cache.inspect_calibration_record()""]
    TorchChoice --> TierCalc[""mineru.model.runtime.tier_recommendation.tiers_for_hardware()""]
    CalibInspection --> TierCalc
    TierCalc --> VLMResolution[""mineru.model.vlm.selector.resolve_vlm_engine()""]
    VLMResolution --> PreflightCheck[""mineru.parser.tier.required_modules_for_tier()""]
    PreflightCheck --> Ready[""ReadyForExecution""]
```

The configuration values for `small_backend` and `vlm.engine` are resolved dynamically and checked against installed package markers before initializing inference sessions [mineru/model/runtime/tier_recommendation.py:75-76](). Remote VLM endpoints bypass local VLM engine dependency requirements [mineru/model/runtime/tier_recommendation.py:76]().

Sources: `mineru/model/runtime/tier_recommendation.py:20-150`, `mineru/model/runtime/device.py:1-35`, `docs/next/cli/mineru-kit-api-server.md:51`

---

# Page: Core Parsing Architecture

# Core Parsing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/middle-json/README.md](docs/next/middle-json/README.md)
- [docs/next/middle-json/envelope.md](docs/next/middle-json/envelope.md)
- [mineru/backend/analysis/contracts.py](mineru/backend/analysis/contracts.py)
- [mineru/backend/analysis/pdf/constants.py](mineru/backend/analysis/pdf/constants.py)
- [mineru/backend/analysis/pdf/formulas.py](mineru/backend/analysis/pdf/formulas.py)
- [mineru/backend/analysis/pdf/normalization.py](mineru/backend/analysis/pdf/normalization.py)
- [mineru/backend/analysis/pdf/pipeline.py](mineru/backend/analysis/pdf/pipeline.py)
- [mineru/backend/analyze.py](mineru/backend/analyze.py)
- [mineru/backend/postprocess/__init__.py](mineru/backend/postprocess/__init__.py)
- [mineru/backend/postprocess/legacy_schema_adapter.py](mineru/backend/postprocess/legacy_schema_adapter.py)
- [mineru/render/structured_content.py](mineru/render/structured_content.py)
- [tests/unittest/test_backend_architecture.py](tests/unittest/test_backend_architecture.py)
- [tests/unittest/test_docvortex_protocol.py](tests/unittest/test_docvortex_protocol.py)
- [tests/unittest/test_legacy_schema_adapter.py](tests/unittest/test_legacy_schema_adapter.py)
- [tests/unittest/test_model_json.py](tests/unittest/test_model_json.py)
- [tests/unittest/test_pdf_analyze_visual_blocks.py](tests/unittest/test_pdf_analyze_visual_blocks.py)
- [tests/unittest/test_pdf_layout_integration.py](tests/unittest/test_pdf_layout_integration.py)
- [tests/unittest/test_pdf_text_block_normalization.py](tests/unittest/test_pdf_text_block_normalization.py)

</details>



The core parsing architecture of MinerU 4.x provides a unified ingestion and transformation pipeline that converts raw document bytes (PDF, HTML, EPUB, Office, CSV, OFD) into structured `ParseResult` instances and rich output formats. The architecture decouples model-specific feature extraction from intermediate schemas and rendering pipelines via the `docvortex` integration boundary [mineru/backend/analyze.py:8-17]().

For deep dives into specific subsystems, refer to the child pages:
- [Parser Contracts: DocumentParser & ParseResult](#2.1) — Abstractions in `mineru/parser/base.py`, page-range handling, and file-type detection.
- [middle_json Schema 2.0](#2.2) — Schema contract, envelope, namespaces, and migration adapters.
- [Rendering & Output Formats](#2.3) — The `mineru/render` package and artifact materialization (`ParseResult.save`).
- [PDF Analysis Pipeline](#2.4) — The `mineru/backend/analysis/pdf` pipeline, batching, and analysis entrypoints.
- [Non-PDF & Flash Format Support](#2.5) — HTML, EPUB, ODF, RTF, OFD, Office, and CSV flash parsing.
- [Post-Processing & LLM-Aided Refinement](#2.6) — Post-processing, title leveling, and LLM-aided table cell continuation.

---

## 1. End-to-End Parsing Flow

When a client initiates document parsing through the CLI, API, or Python SDK, raw bytes flow through a deterministic sequence managed by `MinerUParser`: type detection, file-specific analysis, model-to-middle standardization, optional LLM post-processing, and multi-format rendering.

Title: "End-to-End Document Parsing Flow bridging Natural Language Requests to Code Entities"
```mermaid
graph TD
    NLInput["Raw Document Bytes"] --> ParserClass["mineru.parser.mineru_parser.MinerUParser.parse()"]
    ParserClass --> AnalysisFacade["mineru.backend.analyze.doc_analyze()"]
    AnalysisFacade --> RawModel["docvortex.schema.ModelJson"]
    RawModel --> PostProc["mineru.backend.postprocess.document.model_json_to_middle_json()"]
    PostProc --> SchemaObj["docvortex.schema.MiddleJson"]
    SchemaObj --> ResultClass["mineru.parser.base.ParseResult"]
    ResultClass --> RenderMethod["ParseResult.markdown() / ParseResult.save()"]
```
Sources: [mineru/backend/analyze.py:32-92]()

---

## 2. Dispatch and Backend Execution

The core dispatch logic routes incoming documents based on their detected file suffix to specialized analyzer pipelines, returning standardized intermediate representations.

Title: "File Type Dispatch and Execution Architecture"
```mermaid
graph TD
    Entry["mineru.backend.analyze.doc_analyze()"] --> Check{"file_suffix"}
    Check -->|"pdf"| PDF["mineru.backend.analysis.pdf.pipeline.analyze_pdf"]
    Check -->|"csv / tsv"| CSV["mineru.backend.analysis.csv.analyze_csv"]
    Check -->|"epub"| EPUB["mineru.backend.analysis.epub.analyze_epub"]
    Check -->|"html"| HTML["mineru.backend.analysis.html.analyze_html"]
    Check -->|"mhtml"| MHTML["mineru.backend.analysis.mhtml.analyze_mhtml"]
    Check -->|"ofd"| OFD["mineru.backend.analysis.ofd.analyze_ofd"]
    Check -->|"office/rtf"| Office["mineru.backend.analysis.office.analyze_office"]
    PDF --> ModelJson["docvortex.schema.ModelJson"]
    CSV --> ModelJson
    EPUB --> ModelJson
    HTML --> ModelJson
    MHTML --> ModelJson
    OFD --> ModelJson
    Office --> ModelJson
    ModelJson --> PostProc["mineru.backend.postprocess.document.model_json_to_middle_json()"]
    PostProc --> ReturnResult["ParseResult & MiddleJson"]
```
Sources: [mineru/backend/analyze.py:32-92]()

---

## 3. Subsystem Overviews and Child Page Links

### 2.1 Parser Contracts: DocumentParser & ParseResult
The abstract base class `DocumentParser` defines synchronous and asynchronous parse interfaces (`parse`, `parse_async`, `parse_batch`, `parse_batch_async`). `ParseResult` encapsulates the `MiddleJson` payload, providing lazy rendering methods (`markdown()`, `structured_content()`) and asset persistence via `save(writer)`. The `MinerUParser` class implements these contracts, handling input preparation, file type detection, and page range processing.
- **For details, see [Parser Contracts: DocumentParser & ParseResult](#2.1).**

Sources: [mineru/backend/analyze.py:8-17]()

### 2.2 middle_json Schema 2.0
MinerU uses Middle JSON Schema 2.0 (`schema_version` field), which strictly structures pages, blocks, and inline spans while isolating backend metadata and product extensions under `extensions["mineru"]`. The `ParseResult.from_dict` and `ParseResult.to_dict` methods handle serialization and deserialization of this schema.
- **For details, see [middle_json Schema 2.0](#2.2).**

Sources: [docs/next/middle-json/envelope.md:7-19]()

### 2.3 Rendering & Output Formats
The `mineru/render` package supports various target formats, including Markdown, HTML, LaTeX, DOCX, EPUB, and PDF. `ParseResult` provides methods like `markdown()` and `structured_content()` for direct output. The `ParseResult.save()` method materializes the `MiddleJson`, text artifacts, and image assets into a target `DataWriter`.
- **For details, see [Rendering & Output Formats](#2.3).**

Sources: [mineru/render/structured_content.py:12-24]()

### 2.4 PDF Analysis Pipeline
Located under `mineru/backend/analysis/pdf`, the PDF pipeline manages window/page batching, native text extraction, script detection, text styles, table region handling, formula extraction, and geometry normalization. Normalization steps include title splitting and cleaning PDF metadata. The pipeline also handles visual block rotation and image cropping.
- **For details, see [PDF Analysis Pipeline](#2.4).**

Sources: [mineru/backend/analysis/pdf/pipeline.py:86-114](), [mineru/backend/analysis/pdf/normalization.py:44-65]()

### 2.5 Non-PDF & Flash Format Support
Non-PDF formats such as HTML, EPUB, ODF, RTF, OFD, legacy office formats, and CSV are parsed in flash mode through specialized analyzer submodules under `mineru/backend/analysis/`. These utilize fast paths for text-heavy extensions and incorporate strict resource limits.
- **For details, see [Non-PDF & Flash Format Support](#2.5).**

Sources: [mineru/backend/analyze.py:60-84]()

### 2.6 Post-Processing & LLM-Aided Refinement
The `mineru/backend/postprocess` package handles legacy schema migration, title leveling, and asynchronous LLM-aided refinement. Features such as title leveling and table cell continuation execute over standardized `MiddleJson` instances.
- **For details, see [Post-Processing & LLM-Aided Refinement](#2.6).**

Sources: [mineru/backend/analyze.py:86-92](), [mineru/backend/postprocess/legacy_schema_adapter.py:98-123]()

---

# Page: Parser Contracts: DocumentParser & ParseResult

# Parser Contracts: DocumentParser & ParseResult

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/metadata.md](docs/next/metadata.md)
- [docs/next/page-ranges.md](docs/next/page-ranges.md)
- [mineru/doclib/background/compaction.py](mineru/doclib/background/compaction.py)
- [mineru/doclib/core/file_io.py](mineru/doclib/core/file_io.py)
- [mineru/filetypes.py](mineru/filetypes.py)
- [mineru/integrations/docvortex.py](mineru/integrations/docvortex.py)
- [mineru/kit/gradio/page_range.py](mineru/kit/gradio/page_range.py)
- [mineru/parser/base.py](mineru/parser/base.py)
- [mineru/parser/file_type.py](mineru/parser/file_type.py)
- [mineru/parser/mineru_parser.py](mineru/parser/mineru_parser.py)
- [mineru/resources/epub_preview/viewer.html](mineru/resources/epub_preview/viewer.html)
- [mineru/resources/epub_preview/viewer.js](mineru/resources/epub_preview/viewer.js)
- [tests/unittest/test_doclib_file_io.py](tests/unittest/test_doclib_file_io.py)
- [tests/unittest/test_document_resource_limits.py](tests/unittest/test_document_resource_limits.py)
- [tests/unittest/test_filetypes.py](tests/unittest/test_filetypes.py)
- [tests/unittest/test_kit_gradio_epub_preview.py](tests/unittest/test_kit_gradio_epub_preview.py)
- [tests/unittest/test_middle_json_validator.py](tests/unittest/test_middle_json_validator.py)
- [tests/unittest/test_parse_result_contract.py](tests/unittest/test_parse_result_contract.py)
- [tests/unittest/test_source_metadata.py](tests/unittest/test_source_metadata.py)

</details>



## Purpose and Scope

The parser subsystem serves as the primary programmatic gateway for transforming raw document bytes or file paths into structured, queryable, and exportable intermediate representations (`MiddleJson`). This page details the abstract interfaces, data containers, routing rules, input preparation mechanisms, and docvortex boundary contracts that govern how documents enter MinerU and how their outputs are structured, validated, and serialized.

Sources: [mineru/parser/base.py:1-164](), [mineru/filetypes.py:1-196]()

---

## 1. Abstraction Layers: DocumentParser & ParseResult

The parser subsystem establishes a clean separation between the interface contracts (`DocumentParser`) and the materialized representation of parsed content (`ParseResult`).

### DocumentParser ABC

`DocumentParser` is an abstract base class defined in `mineru/parser/base.py` that specifies standard entrypoints for document parsing:
- `parse(path, *, page_range)`: Synchronously parses a document path into a `ParseResult` [mineru/parser/base.py:112-122]().
- `parse_async(path, *, page_range)`: Asynchronously parses a document, defaulting to `asyncio.to_thread` wrapping `parse()` [mineru/parser/base.py:124-133]().
- `parse_batch(...)` / `parse_batch_async(...)`: Batch parsing hooks for multiple paths [mineru/parser/base.py:134-151]().
- Context manager support (`__enter__`, `__exit__`, `close()`) for resource reclamation [mineru/parser/base.py:152-164]().

### ParseResult Dataclass

`ParseResult` encapsulates the structured middle representation (`middle_json`) and exposes lazy rendering methods and persistence handlers [mineru/parser/base.py:20-101]().
- **Properties**: Exposes top-level pages directly via `pages`, delegating to `MiddleJson` [mineru/parser/base.py:30-34]().
- **Serialization**: `to_dict()`, `from_dict()`, `to_json()`, and `from_json()` validate payload metadata and schema version constraints [mineru/parser/base.py:35-59](). `ParseResult.from_dict()` specifically validates the `mineru` metadata extension [mineru/parser/base.py:37-39](). `ParseResult.to_dict()` excludes `image_base64` for PDF files to adhere to conventions [mineru/parser/base.py:43-47]().
- **Rendering Shortcuts**: `markdown()` and `structured_content()` delegate to the underlying rendering modules with options for markers and base URLs [mineru/parser/base.py:60-79]().
- **Persistence**: `save(writer)` materializes middle assets, validates them, and writes out structured text files (`markdown.md`, `middle_json.json`, `structured_content.json`) along with materialized images using a `DataWriter` [mineru/parser/base.py:80-98]().
- **Defensive Copying**: `export_pages()` returns a defensive deepcopy of the page tree to prevent caller mutations from polluting internal parser state [mineru/parser/base.py:99-102]().

Title: "Parsing Execution Flow: Natural Language to Code Entities"
```mermaid
graph TD
    ClientCode["ClientCode"] --> DocumentParser["DocumentParser mineru/parser/base.py"]
    DocumentParser --> MinerUParser["MinerUParser mineru/parser/mineru_parser.py"]
    MinerUParser --> Analyze["doc_analyze() mineru/backend/analyze.py"]
    Analyze --> ParseResult["ParseResult mineru/parser/base.py"]
    ParseResult --> MiddleJson["MiddleJson mineru/types.py"]
```
Sources: [mineru/parser/base.py:20-164]()

---

## 2. MinerUParser Input Preparation & Execution Flow

`MinerUParser` inherits from `DocumentParser` and implements concrete execution for PDF, EPUB, HTML, OFD, images, CSV, and Office/RTF/ODF formats [mineru/parser/mineru_parser.py:45-50]().

### Input Preparation (`_PreparedInput`)

Before dispatching to analysis backends, input preparation reads file bytes, detects suffixes via helper functions, normalizes page ranges, and handles image conversions [mineru/parser/mineru_parser.py:141-150]().
- **Image Conversion**: Raster images (`IMAGE_EXTENSIONS`) are automatically converted into internal PDF documents before analysis [mineru/parser/mineru_parser.py:159-178]().
- **Prepared State**: Encapsulated in `_PreparedInput` holding file names, raw bytes, file suffixes, source contexts, and retained page indices [mineru/parser/mineru_parser.py:33-42]().

Title: "MinerUParser Execution and Input Preparation Pipeline"
```mermaid
graph TD
    PathOrBytes["PathOrBytes"] --> Prep["_prepare_input() mineru/parser/mineru_parser.py"]
    Prep --> SuffixCheck{"File Suffix Type"}
    SuffixCheck -->|Image| ImgConv["PDFDocument.from_image() docvortex"]
    SuffixCheck -->|PDF| PdfPrep["Normalize Page Range & Retention"]
    SuffixCheck -->|Flash-Only| FlashPrep["Direct Flash Route"]
    ImgConv --> RunAnalysis["_run_analysis() doc_analyze() mineru/backend/analyze.py"]
    PdfPrep --> RunAnalysis
    FlashPrep --> RunAnalysis
    RunAnalysis --> Result["ParseResult mineru/parser/base.py"]
```
Sources: [mineru/parser/mineru_parser.py:73-88](), [mineru/parser/mineru_parser.py:113-140](), [mineru/parser/mineru_parser.py:141-184]()

---

## 3. Page-Range Handling & File Type Routing Architecture

Input routing and capability classification rely on extension classifiers defined in `mineru/filetypes.py`.

### Extension Categories

- **Tiered Parse Extensions**: PDF and raster image extensions (`TIERED_PARSE_EXTENSIONS`) supporting multi-tier inference (`flash`, `basic`, `standard`, `advanced`) [mineru/filetypes.py:50]().
- **Flash-Only Parse Extensions**: Office documents (`OFFICE_EXTENSIONS`), ODF (`ODF_EXTENSIONS`), EPUB (`EPUB_EXTENSIONS`), HTML/MHTML (`HTML_EXTENSIONS`, `MHTML_EXTENSIONS`), OFD (`OFD_EXTENSIONS`), and CSV/TSV (`CSV_EXTENSIONS`) which execute via fast paths [mineru/filetypes.py:54-56]().
- **Text Extensions**: Plain text, Markdown, RST, and LaTeX (`TEXT_EXTENSIONS`) ingestible by doclib but skipping structured parsing [mineru/filetypes.py:46-48]().

### Page-Range Validation

- Granular page selection via string inputs like `"1-5,r3-r1"` is supported exclusively for PDF documents (`PAGE_RANGE_PARSE_EXTENSIONS`) [mineru/filetypes.py:52]().
- Passing a page range to non-PDF formats (such as images, EPUB, or HTML) raises an `InvalidRequestError` with code `page_range_invalid` [mineru/parser/mineru_parser.py:181-184]().

Title: "File Type Resolution and Tier Enforcement Architecture"
```mermaid
graph TD
    InputPathOrBytes["InputPathOrBytes"] --> Normalize["normalize_parse_extension() mineru/filetypes.py"]
    Normalize --> FileType["file_type_for_extension() mineru/filetypes.py"]
    FileType --> TierCheck["ensure_tier_supported_for_parse_extension() mineru/filetypes.py"]
    TierCheck --> EffectiveTier["batch_effective_parse_tier() mineru/filetypes.py"]
```
Sources: [mineru/filetypes.py:1-196](), [mineru/parser/mineru_parser.py:181-184]()

---

## 4. The DocVortex Ownership Boundary & Protocol Integration

MinerU integrates with `docvortex` while maintaining clear domain boundaries.

### Domain Boundaries

- **DocVortex Ownership**: Owns native document parsing, PDF basic access/classification, core document types, deterministic post-processing, asset materialization, and generic rendering formats (Markdown, HTML, LaTeX, DOCX, EPUB, PDF, Structured Content) [mineru/parser/base.py:80-98]().
- **MinerU Ownership**: Owns OCR, VLM, and Hybrid inference pipelines, model lifecycle management, LLM-aided post-processing, product tier selection strategies, CLI, V1 REST API, Gradio WebUI, and the Doclib SQLite document library [mineru/parser/mineru_parser.py:45-50]().

### Schema 2.0 Protocol Contract & Legacy Compatibility

Parsed payloads conform to Middle JSON Schema 2.0 (`schema: docvortex.middle`, `schema_version: "2.0"`) [mineru/parser/base.py:17](). MinerU records execution metadata in `extensions["mineru"]`, strictly validated by `MinerUMetadata` (`extra="forbid"`) [mineru/integrations/docvortex.py:28-35](). Legacy payloads are safely read and converted via `read_cached_middle_json` at persistence boundaries [mineru/doclib/background/compaction.py:17](). `ParseResult.from_json()` and `ParseResult.from_dict()` explicitly reject older schema versions or malformed JSON that do not conform to the current `MiddleJson` structure, requiring re-parsing of the source document [tests/unittest/test_parse_result_contract.py:135-183]().

Title: "ParseResult Serialization and Persistence Pipeline"
```mermaid
graph TD
    ParseResult["ParseResult mineru/parser/base.py"] --> Serializer["MiddleJson.to_dict() mineru/types.py"]
    ParseResult --> Deserializer["MiddleJson.from_dict() mineru/types.py"]
    ParseResult --> Materializer["materialize_middle() docvortex.export"]
    Materializer --> Writer["DataWriter mineru/parser/writer.py"]
```
Sources: [mineru/parser/base.py:1-102](), [mineru/integrations/docvortex.py:28-35](), [mineru/doclib/background/compaction.py:17](), [tests/unittest/test_parse_result_contract.py:135-183]()

---

# Page: middle_json Schema 2.0

# middle_json Schema 2.0

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.zcodeignore](.zcodeignore)
- [docs/en/reference/migration_4.md](docs/en/reference/migration_4.md)
- [docs/en/usage/compatibility.md](docs/en/usage/compatibility.md)
- [docs/next/middle-json/README.md](docs/next/middle-json/README.md)
- [docs/next/middle-json/current-medium.md](docs/next/middle-json/current-medium.md)
- [docs/next/middle-json/envelope.md](docs/next/middle-json/envelope.md)
- [docs/zh/reference/migration_4.md](docs/zh/reference/migration_4.md)
- [docs/zh/usage/compatibility.md](docs/zh/usage/compatibility.md)
- [mineru/backend/postprocess/__init__.py](mineru/backend/postprocess/__init__.py)
- [mineru/backend/postprocess/legacy_schema_adapter.py](mineru/backend/postprocess/legacy_schema_adapter.py)
- [mineru/render/structured_content.py](mineru/render/structured_content.py)
- [mineru/types.py](mineru/types.py)
- [tests/unittest/test_backend_architecture.py](tests/unittest/test_backend_architecture.py)
- [tests/unittest/test_docvortex_import_boundary.py](tests/unittest/test_docvortex_import_boundary.py)
- [tests/unittest/test_docvortex_protocol.py](tests/unittest/test_docvortex_protocol.py)
- [tests/unittest/test_legacy_schema_adapter.py](tests/unittest/test_legacy_schema_adapter.py)
- [tests/unittest/test_model_json.py](tests/unittest/test_model_json.py)
- [tests/unittest/test_pdf_tight_spacing.py](tests/unittest/test_pdf_tight_spacing.py)

</details>



## Purpose and Scope

This page documents the **Middle JSON Schema 2.0** contract, which serves as the central standardized intermediate representation (IR) in MinerU 4.x. Middle JSON decouples raw model detection outputs (from PDF pipelines, VLM engines, hybrid processors, or office document parser flows) from final formatting renderers (Markdown, HTML, DOCX, EPUB, Structured Content, and Content Lists).

Specifically, this document covers:
- The unified envelope and protocol metadata (`schema`, `schema_version`, `metadata`, `extensions`).
- The structural distinction between `ModelJson` (raw model outputs with index maps) and `MiddleJson` (normalized document hierarchy).
- The Pydantic v2 discriminated union definitions for blocks, containers, and inline spans (`InlineSpan`).
- Legacy schema adapters and migration paths for MinerU 3.4.5 and older payloads.

Sources: [docs/next/middle-json/README.md:1-22](), [docs/next/middle-json/envelope.md:1-24]()

---

## Unified Envelope & Protocol Contract

Middle JSON 2.0 adopts the unified `docvortex.schema` envelope specification. MinerU no longer maintains a separate document wrapper; instead, both `ModelJson` and `MiddleJson` share a standardized top-level structure re-exported in `mineru/types.py` [mineru/types.py:6-85]().

### Envelope Structure
```json
{
  "schema": "docvortex.middle",
  "schema_version": "2.0",
  "metadata": {
    "file_suffix": "pdf",
    "producer": {"name": "mineru", "version": "4.0.0b1"}
  },
  "extensions": {"mineru": {"tier": "standard", "parse_mode": "txt"}},
  "is_full_document": true,
  "pages": []
}
```

- `schema`: Identifies the schema domain (`docvortex.middle` for `MiddleJson`, `docvortex.model` for `ModelJson`) [mineru/types.py:80-85]().
- `schema_version`: Strictly constrained to `"2.0"` [docs/next/middle-json/current-medium.md:31-45]().
- `metadata`: Contains `file_suffix` and `producer` information [docs/next/middle-json/envelope.md:11-14]().
- `extensions`: Optional product records; MinerU records actual `tier` (`flash`/`basic`/`standard`/`advanced`) and final `parse_mode` (`txt`/`ocr`) under `extensions.mineru` [docs/next/middle-json/envelope.md:15]().
- `is_full_document`: Boolean flag indicating whether the parse covers the entire document [docs/next/middle-json/envelope.md:16]().

Sources: [docs/next/middle-json/envelope.md:1-39](), [mineru/types.py:80-85]()

---

## ModelJson vs. MiddleJson

The parsing architecture separates raw model inference artifacts from the clean, normalized layout tree.

Title: ModelJson and MiddleJson Processing Pipeline
```mermaid
graph TD
    NaturalLanguageSpace["Natural Language Space: Document Input Bytes"] --> DocAnalyze["doc_analyze and aio_doc_analyze"]
    DocAnalyze --> ModelJsonRawBlocks["Raw Model Output Blocks"]
    
    ModelJsonRawBlocks --> Normalize["model_json_to_middle_json"]
    Normalize --> MiddleJsonNormalizedHierarchy["Normalized Document Hierarchy"]

    ModelJsonRawBlocks -.-> ModelJsonCodeEntity["docvortex.schema.ModelJson"]
    MiddleJsonNormalizedHierarchy -.-> MiddleJsonCodeEntity["docvortex.schema.MiddleJson"]
    MiddleJsonNormalizedHierarchy -.-> PageInfoCodeEntity["docvortex.schema.PageInfo"]
```
Sources: [docs/next/middle-json/README.md:10-21](), [mineru/types.py:80-85]()

### ModelJson
- Designed to hold raw detection blocks straight from layout, OCR, and formula models [docs/next/middle-json/current-medium.md:25-38]().
- Contains `pages` (a list of raw block lists per page) and `page_index_map` (mapping page indices when parsing subset ranges) [docs/next/middle-json/current-medium.md:25-38]().
- Uses `extra="forbid"` Pydantic v2 validation rules [docs/next/middle-json/current-medium.md:18-20]().

### MiddleJson & PageInfo
- Contains `pages` as a list of `PageInfo` objects. Each `PageInfo` encapsulates `page_idx` and a clean list of top-level `PageBlock` items [docs/next/middle-json/current-medium.md:39-52]().
- Top-level blocks must have unique, strictly increasing `index` values. Fixed-layout inputs (PDF and OFD) require valid `[0, 1]` normalized bounding boxes (`bbox`), whereas non-fixed formats may omit them [docs/next/middle-json/current-medium.md:39-52]().

Sources: [docs/next/middle-json/current-medium.md:25-52](), [mineru/types.py:80-85]()

---

## Blocks, Containers, and InlineSpans

Schema 2.0 standardizes text formatting and natural language representations by eliminating legacy markup tags in favor of a typed `InlineSpan` discriminated union [docs/next/middle-json/current-medium.md:53-68]().

### InlineSpan Types
1. **`TextSpan`**: Contains text `content` (at least one character) and normalized `styles` (`bold`, `italic`, `underline`, `emphasis`, `strikethrough`, `superscript`, `subscript`) [docs/next/middle-json/current-medium.md:70-76](). Adjacent identical styles are automatically merged [docs/next/middle-json/current-medium.md:76]().
2. **`EquationInlineSpan`**: Stores LaTeX strings without outer delimiters (`$`/`\(`), forbidding empty values [docs/next/middle-json/current-medium.md:78-83]().
3. **`CodeInlineSpan`**: Stores inline code snippets [docs/next/middle-json/current-medium.md:78-83]().
4. **`HyperlinkSpan`**: Validates target `url` against strict security policies and wraps nested inline spans [docs/next/middle-json/current-medium.md:85-90]().

### Block Discriminators
Public block discriminators cover text elements (`text`, `ref_text`, `doc_title`, `paragraph_title`, `header`, `footer`, `page_number`, `aside_text`, `page_footnote`, etc.) carrying `content` as `list[InlineSpan]` [docs/next/middle-json/current-medium.md:94-110]().

Visual container blocks (`image`, `table`, `chart`, `code`) maintain specific bodies (`image_body`, `table_body`, `chart_body`, `code_body`, or `algorithm_body`) alongside caption and footnote annotations [docs/next/middle-json/current-medium.md:126-141]().

Sources: [docs/next/middle-json/current-medium.md:53-141](), [mineru/types.py:40-85]()

---

## Legacy Schema Adapters and Migration

To maintain robust compatibility or handle historical ingestion boundaries, MinerU provides adapters like `legacy_page_to_model_list()` defined in `mineru/backend/postprocess/legacy_schema_adapter.py` [mineru/backend/postprocess/legacy_schema_adapter.py:98-123]().

Title: Legacy Schema Adapter & Persistence Read Data Flow
```mermaid
graph TD
    NaturalLanguageSpace["Natural Language Space: Legacy Storage Payload"] --> DoclibStorage["DoclibPersistenceStorage"]
    DoclibStorage --> ReadCached["read_cached_middle_json"]
    ReadCached --> LegacyAdapter["legacy_page_to_model_list"]

    LegacyAdapter -.-> MiddleJsonCodeEntity["mineru.types.MiddleJson"]
    LegacyAdapter -.-> BlockCodeEntity["docvortex.schema.Block"]
```
Sources: [mineru/backend/postprocess/legacy_schema_adapter.py:98-123](), [docs/next/middle-json/envelope.md:49-57]()

### Legacy Adaptation Details
- Translates legacy single-page Middle JSON structures (`preproc_blocks`, `para_blocks`, `lines`, `spans`) into raw model block lists [mineru/backend/postprocess/legacy_schema_adapter.py:98-123]().
- Flattens visual parent blocks, converts legacy tag syntax, and synthesizes placeholder bounding boxes if page dimensions are missing [mineru/backend/postprocess/legacy_schema_adapter.py:103-153]().
- Unrecognized or broken formats reject legacy parsing and require a fresh reparse as enforced in unit tests [tests/unittest/test_legacy_schema_adapter.py:29-32]().

Sources: [mineru/backend/postprocess/legacy_schema_adapter.py:98-153](), [tests/unittest/test_legacy_schema_adapter.py:29-32]()

---

## Rendering Integration & Data Flow

Middle JSON 2.0 serves as the direct input for all downstream renderers through dedicated public facades such as `mineru/render/structured_content.py` [mineru/render/structured_content.py:12-24]().

Title: Renderer Facade and Code Entities
```mermaid
graph LR
    MiddleJsonInput["mineru.types.MiddleJson"] --> StructuredRender["render_structured_content"]
    MiddleJsonInput --> MarkdownRender["docvortex.render.markdown"]
    MiddleJsonInput --> HtmlRender["docvortex.render.html"]

    StructuredRender --> StructuredOutput["StructuredContentDict"]
    MarkdownRender --> MarkdownOutput["MultiModalMarkdown"]
    HtmlRender --> HtmlOutput["VersionedHTML"]
```
Sources: [mineru/render/structured_content.py:12-24](), [mineru/types.py:80-85]()

Renderers operate directly on the strict Pydantic block and span hierarchy, ensuring deterministic transformations without needing backend-specific temporary fields [docs/next/middle-json/current-medium.md:146-153]().

Sources: [mineru/render/structured_content.py:12-24](), [docs/next/middle-json/current-medium.md:146-153](), [mineru/types.py:80-85]()

---

# Page: Rendering & Output Formats

# Rendering & Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/middle-json/rendering.md](docs/next/middle-json/rendering.md)
- [mineru/render/__init__.py](mineru/render/__init__.py)
- [mineru/render/_internal/__init__.py](mineru/render/_internal/__init__.py)
- [mineru/render/_internal/content_list/__init__.py](mineru/render/_internal/content_list/__init__.py)
- [mineru/render/_internal/content_list/common.py](mineru/render/_internal/content_list/common.py)
- [mineru/render/_internal/content_list/v1.py](mineru/render/_internal/content_list/v1.py)
- [mineru/render/_internal/content_list/v2.py](mineru/render/_internal/content_list/v2.py)
- [mineru/render/api.py](mineru/render/api.py)
- [mineru/render/content_list.py](mineru/render/content_list.py)
- [mineru/render/content_list_v2.py](mineru/render/content_list_v2.py)
- [mineru/render/contracts.py](mineru/render/contracts.py)
- [mineru/render/docx.py](mineru/render/docx.py)
- [mineru/render/epub.py](mineru/render/epub.py)
- [mineru/render/html.py](mineru/render/html.py)
- [mineru/render/markdown.py](mineru/render/markdown.py)
- [mineru/render/pdf.py](mineru/render/pdf.py)
- [tests/unittest/test_content_list_render.py](tests/unittest/test_content_list_render.py)
- [tests/unittest/test_content_list_v2_render.py](tests/unittest/test_content_list_v2_render.py)
- [tests/unittest/test_markdown_render.py](tests/unittest/test_markdown_render.py)
- [tests/unittest/test_render_api.py](tests/unittest/test_render_api.py)

</details>



This page covers the `mineru/render` package, which provides a unified rendering API and contract system to transform strict `MiddleJson` documents into nine distinct output formats (`markdown`, `html`, `latex`, `docx`, `epub`, `pdf`, `structured_content`, `content_list`, and `content_list_v2`). It details the public facade, options classes, individual format renderers, internal dependency boundaries, and how artifacts and images are materialized.

Sources: [mineru/render/__init__.py:1-60](), [mineru/render/api.py:1-246](), [docs/next/middle-json/rendering.md:1-50]()

---

## 1. Unified Render API & Contracts

The rendering subsystem is exposed via `mineru.render.render()`, which routes a validated `MiddleJson` instance to the appropriate format-specific rendering engine based on the `RenderFormat` enum [mineru/render/contracts.py:24-36](), [mineru/render/api.py:135-146](). 

Diagram: "Unified Render Dispatch Architecture"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["UnifiedRenderEntrypoint"]
    B["FormatSelector"]
    C["MarkdownGenerator"]
    D["ContentListV1Generator"]
    E["ContentListV2Generator"]
    F["DocxGenerator"]
    G["HtmlGenerator"]
    H["LatexGenerator"]
    I["EpubGenerator"]
    J["PdfGenerator"]
    K["StructuredContentGenerator"]
  end
  subgraph "CodeEntitySpace"
    A --> L["mineru.render.api.render"]
    B --> M["mineru.render.contracts.RenderFormat"]
    C --> N["mineru.render.markdown.render_markdown"]
    D --> O["mineru.render.content_list.render_content_list"]
    E --> P["mineru.render.content_list_v2.render_content_list_v2"]
    F --> Q["mineru.render.docx.render_docx"]
    G --> R["mineru.render.html.render_html"]
    H --> S["mineru.render.latex.render_latex"]
    I --> T["mineru.render.epub.render_epub"]
    J --> U["mineru.render.pdf.render_pdf"]
    K --> V["mineru.render.structured_content.render_structured_content"]
  end
```
Sources: [mineru/render/contracts.py:24-36](), [mineru/render/api.py:135-146](), [mineru/render/markdown.py:10-27](), [mineru/render/docx.py:13-22]()

### Render Options & Format Matrix

Each format accepts specific option configurations, defined in `mineru/render/contracts.py` and backed by `docvortex.render` abstractions [mineru/render/contracts.py:1-101]():

| `RenderFormat` | Options Class | Return Type | Source Module |
| --- | --- | --- | --- |
| `MARKDOWN` | `MarkdownRenderOptions` | `str` | [mineru/render/markdown.py]() |
| `HTML` | `HtmlRenderOptions` | `str` | [mineru/render/html.py]() |
| `LATEX` | `LatexRenderOptions` | `str` | [mineru/render/latex.py]() |
| `DOCX` | `DocxRenderOptions` | `bytes` | [mineru/render/docx.py]() |
| `EPUB` | `EpubRenderOptions` | `bytes` | [mineru/render/epub.py]() |
| `PDF` | `PdfRenderOptions` | `bytes` | [mineru/render/pdf.py]() |
| `STRUCTURED_CONTENT` | `StructuredContentRenderOptions` | `dict[str, Any]` | [mineru/render/structured_content.py]() |
| `CONTENT_LIST` | `ContentListRenderOptions` | `list[dict[str, Any]]` | [mineru/render/content_list.py]() |
| `CONTENT_LIST_V2` | `ContentListV2RenderOptions` | `list[list[dict[str, Any]]]` | [mineru/render/content_list_v2.py]() |

The `render()` function performs strict type checking on both the input `MiddleJson` object and the provided `RenderOptions`, raising a `TypeError` on mismatched pairs [mineru/render/api.py:143-146](). All renderers execute on deep copies of the input, guaranteeing that source trees are never mutated during rendering [docs/next/middle-json/rendering.md:47-50]().

Sources: [mineru/render/contracts.py:1-101](), [mineru/render/api.py:36-215](), [docs/next/middle-json/rendering.md:1-50]()

### Internal Dependency Boundaries

Public facade modules (`markdown.py`, `html.py`, `latex.py`, `docx.py`, `epub.py`, `pdf.py`, `content_list.py`, `content_list_v2.py`, and `structured_content.py`) expose stable entrypoints, while actual implementations reside in non-public `mineru.render._internal` or external `docvortex` packages [docs/next/middle-json/rendering.md:51-58](). The `common` sub-modules contain cross-format AST, parsing utilities, list/toc semantics, and render planners. Format-specific private packages depend only on `common`, foundational layers, and themselves without cross-imports [docs/next/middle-json/rendering.md:51-58]().

Sources: [docs/next/middle-json/rendering.md:51-58](), [mineru/render/__init__.py:1-60]()

---

## 2. Text & Document Format Renderers

### Markdown Rendering
Markdown generation is handled by `render_markdown()` in `mineru/render/markdown.py`, which delegates to the underlying `docvortex.render.markdown` engine [mineru/render/markdown.py:10-27](). It incorporates global configuration settings such as LaTeX delimiter styles [mineru/render/markdown.py:26-27](). 

Images are referenced in priority order: `image_path`, `image_base64` data URIs, or constrained HTTP(S) `image_url` fields [docs/next/middle-json/rendering.md:75-76](). `asset_base_url` is prepended to relative paths [docs/next/middle-json/rendering.md:76-77](). Custom block-level image rendering can be injected via the `ImageRenderer` contract [docs/next/middle-json/rendering.md:78-81]().

Sources: [mineru/render/markdown.py:1-30](), [docs/next/middle-json/rendering.md:59-82]()

### LaTeX Rendering
`render_latex()` produces a self-contained UTF-8 `.tex` string using standard document templates (`ctexart` with TeX Live Fandol fonts) [docs/next/middle-json/rendering.md:83-106](). It normalizes headers, merges cross-page text blocks, and escapes content while preserving raw inline/display LaTeX math blocks [docs/next/middle-json/rendering.md:109-112](). Tables are rendered using `longtable` environments [docs/next/middle-json/rendering.md:115-116]().

Sources: [docs/next/middle-json/rendering.md:83-121]()

### Editable DOCX Rendering
`render_docx()` in `mineru/render/docx.py` yields binary `.docx` packages [mineru/render/docx.py:13-22](). It uses an `AssetResolver` callback (`relative_path -> bytes`) to fetch sidecar image assets [docs/next/middle-json/rendering.md:131-133](). 

Diagram: "DocxConversionPipeline"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["MiddleJsonDocument"]
    B["AssetResolverCallback"]
    C["EquationConverterPipeline"]
    D["OutputPackage"]
  end
  subgraph "CodeEntitySpace"
    A --> E["mineru.render.docx.render_docx"]
    B --> F["mineru.render.contracts.AssetResolver"]
    C --> G["latex2mathml -> mathml2omml -> OMML"]
    D --> H["RawDOCXBytes"]
  end
```
Sources: [mineru/render/docx.py:13-22](), [mineru/render/contracts.py:10](), [docs/next/middle-json/rendering.md:131-155]()

Equations are converted via `latex2mathml` and `mathml2omml` into native editable Office Math (OMML) blocks [docs/next/middle-json/rendering.md:152-155](). Tables are mapped via occupancy grids to native Word tables supporting `rowspan`/`colspan` attributes [docs/next/middle-json/rendering.md:158-159](). Failures in asset resolution or parsing throw a structured `DocxRenderError` [mineru/render/docx.py:10](), [docs/next/middle-json/rendering.md:139-141]().

Sources: [mineru/render/docx.py:1-24](), [docs/next/middle-json/rendering.md:124-168]()

### EPUB 3.3 & PDF Rendering
`render_epub()` generates a complete EPUB 3.3 container as bytes [docs/next/middle-json/rendering.md:189-190](). It includes a single `content.xhtml` spine item, static CSS, and available images. The title defaults to the first non-empty `doc_title` or "MinerU Document" [docs/next/middle-json/rendering.md:194-195](). Similar to DOCX, it uses an `asset_resolver` for image assets [docs/next/middle-json/rendering.md:184-185](). `render_pdf()` produces a PDF document as bytes, utilizing an `asset_resolver` and supporting a `document_title` and `PdfLayout` [mineru/render/api.py:209-214]().

Sources: [mineru/render/epub.py:1-26](), [mineru/render/pdf.py:1-28](), [mineru/render/api.py:204-214](), [docs/next/middle-json/rendering.md:169-195]()

---

## 3. Structured Content & Content Lists (V1 / V2)

### Structured Content (`render_structured_content`)
`render_structured_content()` transforms the `MiddleJson` into a dictionary representation, which is a direct mapping of the document's structure [mineru/render/api.py:215-222](). It includes `asset_base_url` for image path resolution and incorporates LaTeX delimiter configurations [mineru/render/structured_content.py:1-27]().

Sources: [mineru/render/structured_content.py:1-27](), [mineru/render/api.py:215-222]()

### Content List V1 (`render_content_list`)
`render_content_list()` flattens multi-page documents into a linear list of content dictionaries [mineru/render/content_list.py:11-23](). It extracts text blocks, table elements, list items, and index links while mapping unit bboxes and page indexes [tests/unittest/test_content_list_render.py:124-143](). The output is a `list[dict[str, Any]]` [mineru/render/api.py:119]().

The internal implementation for Content List V1 is located at `mineru/render/_internal/content_list/v1.py` [mineru/render/_internal/content_list/v1.py:1-198](). It iterates through page units and renders each unit's content, adding bounding box and page index information [mineru/render/_internal/content_list/v1.py:68-78](). Special handling is provided for reference groups, text blocks, titles, footnotes, equations, lists, indices, images, tables, and code blocks [mineru/render/_internal/content_list/v1.py:105-157]().

Sources: [mineru/render/content_list.py:1-25](), [mineru/render/api.py:114-122](), [tests/unittest/test_content_list_render.py:124-143](), [mineru/render/_internal/content_list/v1.py:1-198]()

### Content List V2 (`render_content_list_v2`)
`render_content_list_v2()` structures output into a page-indexed list of lists (`list[list[dict[str, Any]]]`) [mineru/render/api.py:130](), preserving page boundaries and hierarchical block containers [mineru/render/content_list_v2.py:1-25](). It provides specific content structures for paragraphs, titles, page footnotes, auxiliary text, equations, lists, indices, images, tables, charts, and code blocks.

Sources: [mineru/render/content_list_v2.py:1-25](), [mineru/render/api.py:125-132](), [mineru/render/_internal/content_list/v2.py:1-100]()

---

## 4. Artifact Materialization & `ParseResult.save`

When a document parse completes, the resulting data structures are materialized via `ParseResult.save()`, which writes out text artifacts, structured JSON schemas (`MiddleJson` and `ModelJson`), and extracted page images (PNG/JPEG sidecars) to disk.

Diagram: "ArtifactMaterialization"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["ParseResultInstance"]
    B["ArtifactDirectoryWriter"]
    C["AssetSidecarFiles"]
  end
  subgraph "CodeEntitySpace"
    A --> D["mineru.parser.base.ParseResult.save"]
    B --> E["DataWriter / File System"]
    C --> F["Image / Table / Chart PNGs"]
  end
```
Sources: [mineru/parser/base.py:1-85]()

The storage subsystem manages directory layouts and prevents path traversal attacks when resolving relative image paths against target output directories.

Sources: [mineru/parser/base.py:1-85](), [docs/next/middle-json/current-medium.md:1-24]()

---

# Page: PDF Analysis Pipeline

# PDF Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mineru/backend/analysis/contracts.py](mineru/backend/analysis/contracts.py)
- [mineru/backend/analysis/pdf/constants.py](mineru/backend/analysis/pdf/constants.py)
- [mineru/backend/analysis/pdf/formulas.py](mineru/backend/analysis/pdf/formulas.py)
- [mineru/backend/analysis/pdf/images.py](mineru/backend/analysis/pdf/images.py)
- [mineru/backend/analysis/pdf/inline_recognition.py](mineru/backend/analysis/pdf/inline_recognition.py)
- [mineru/backend/analysis/pdf/normalization.py](mineru/backend/analysis/pdf/normalization.py)
- [mineru/backend/analysis/pdf/ocr.py](mineru/backend/analysis/pdf/ocr.py)
- [mineru/backend/analysis/pdf/pipeline.py](mineru/backend/analysis/pdf/pipeline.py)
- [mineru/backend/analysis/pdf/tables.py](mineru/backend/analysis/pdf/tables.py)
- [mineru/backend/analysis/pdf/text/content.py](mineru/backend/analysis/pdf/text/content.py)
- [mineru/backend/analysis/pdf/text/models.py](mineru/backend/analysis/pdf/text/models.py)
- [mineru/backend/analysis/pdf/text/native.py](mineru/backend/analysis/pdf/text/native.py)
- [mineru/backend/analysis/pdf/window.py](mineru/backend/analysis/pdf/window.py)
- [mineru/backend/analyze.py](mineru/backend/analyze.py)
- [mineru/model/vlm/async_runtime.py](mineru/model/vlm/async_runtime.py)
- [mineru/model/vlm/contracts.py](mineru/model/vlm/contracts.py)
- [mineru/model/vlm/handles.py](mineru/model/vlm/handles.py)
- [mineru/model/vlm/text_recognition.py](mineru/model/vlm/text_recognition.py)
- [tests/fixtures/pdf_mixed_font_script_line.json](tests/fixtures/pdf_mixed_font_script_line.json)
- [tests/fixtures/pdf_text_5635_5636/before.md](tests/fixtures/pdf_text_5635_5636/before.md)
- [tests/fixtures/pdf_text_5635_5636/before_middle.json](tests/fixtures/pdf_text_5635_5636/before_middle.json)
- [tests/fixtures/pdf_text_5635_5636/before_model.json](tests/fixtures/pdf_text_5635_5636/before_model.json)
- [tests/fixtures/pdf_text_5635_5636/layout.json](tests/fixtures/pdf_text_5635_5636/layout.json)
- [tests/fixtures/pdf_text_5635_5636/ocr_detection.json](tests/fixtures/pdf_text_5635_5636/ocr_detection.json)
- [tests/fixtures/pdf_text_5635_5636/source.json](tests/fixtures/pdf_text_5635_5636/source.json)
- [tests/fixtures/pdf_text_5635_5636/source.pdf](tests/fixtures/pdf_text_5635_5636/source.pdf)
- [tests/unittest/test_native_pdf_table_pipeline.py](tests/unittest/test_native_pdf_table_pipeline.py)
- [tests/unittest/test_native_span_assignment.py](tests/unittest/test_native_span_assignment.py)
- [tests/unittest/test_pdf_analyze_block_content.py](tests/unittest/test_pdf_analyze_block_content.py)
- [tests/unittest/test_pdf_analyze_visual_blocks.py](tests/unittest/test_pdf_analyze_visual_blocks.py)
- [tests/unittest/test_pdf_layout_integration.py](tests/unittest/test_pdf_layout_integration.py)
- [tests/unittest/test_pdf_memory_lifecycle.py](tests/unittest/test_pdf_memory_lifecycle.py)
- [tests/unittest/test_pdf_mfr_table_routing.py](tests/unittest/test_pdf_mfr_table_routing.py)
- [tests/unittest/test_pdf_native_script_detection.py](tests/unittest/test_pdf_native_script_detection.py)
- [tests/unittest/test_pdf_native_text_5635_5636.py](tests/unittest/test_pdf_native_text_5635_5636.py)
- [tests/unittest/test_pdf_render_session_integration.py](tests/unittest/test_pdf_render_session_integration.py)
- [tests/unittest/test_pdf_text_block_normalization.py](tests/unittest/test_pdf_text_block_normalization.py)
- [tests/unittest/test_pdf_text_styles.py](tests/unittest/test_pdf_text_styles.py)
- [tests/unittest/test_vlm_remote.py](tests/unittest/test_vlm_remote.py)

</details>



## Purpose and Scope
The PDF analysis pipeline (`mineru/backend/analysis/pdf`) handles document ingestion, windowed batching, native text extraction, script detection, text styles, table region handling, formula coordination, normalization, and memory lifecycle management for PDF documents [mineru/backend/analyze.py:32-142](), [mineru/backend/analysis/pdf/text/native.py:72-176](), [tests/unittest/test_pdf_analyze_visual_blocks.py:20-23](). This page documents the low-level architectural contracts, data flow, functions, and classes governing PDF parsing within MinerU 4.x.

Sources: [mineru/backend/analyze.py:32-142](), [mineru/backend/analysis/pdf/text/native.py:72-176](), [tests/unittest/test_pdf_analyze_visual_blocks.py:20-23]()

---

## Public Entrypoints: `doc_analyze` & `aio_doc_analyze`

The high-level entrypoints `doc_analyze` and `aio_doc_analyze` serve as the stable public facades for document analysis across all supported file formats, routing PDF files specifically to the PDF analysis pipeline [mineru/backend/analyze.py:32-142]().

*   `doc_analyze`: Synchronous facade that configures global logging, validates parameters via `_validate_analyze`, reads source properties, and delegates PDF parsing to `analyze_pdf` before constructing the unified `ModelJson` via `_build_model_json` [mineru/backend/analyze.py:32-92]().
*   `aio_doc_analyze`: Asynchronous facade that checks whether native asynchronous VLM execution is supported via `uses_native_async_vlm`, routing to `aio_analyze_pdf` when applicable or falling back to synchronous execution via `run_sync` [mineru/backend/analyze.py:95-141]().

Title: PDF Entrypoint and Pipeline Entity Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Sync_PDF_Analysis"]
        B["Async_PDF_Analysis"]
        C["Document_Lifecycle_Manager"]
        D["Model_JSON_Builder"]
    end

    subgraph "Code_Entity_Space"
        A1["doc_analyze"]
        B1["aio_doc_analyze"]
        C1["analyze_pdf"]
        D1["_build_model_json"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 -->|"calls"| C1
    B1 -->|"calls"| C1
    C1 -->|"yields result to"| D1
```
Sources: [mineru/backend/analyze.py:32-176](), [mineru/backend/analysis/pdf/window.py:70-95]()

---

## Document-Level Lifecycle & Window Batching

Document analysis is orchestrated through windowed batching to optimize memory consumption on large documents [mineru/backend/analysis/pdf/window.py:70-119]().

### Lifecycle Management
*   `_prepare_analysis`: Initializes the `PDFDocument`, resolves the parse mode (`auto`, `txt`, or `ocr`), acquires hybrid model resources, and initializes VLM predictors for high/xhigh efforts [mineru/backend/analysis/pdf/window.py:27-56]().
*   `_close_analysis`: Ensures proper cleanup by closing the `PDFDocument`, releasing hybrid model resources, and trimming the process heap via `trim_process_heap` [mineru/backend/analysis/pdf/window.py:27]().

### Windowed Processing
To prevent excessive memory spikes on long PDFs, documents are divided into fixed-size processing windows controlled by `MINERU_PROCESSING_WINDOW_SIZE` (defaulting to 64 pages) [mineru/backend/analysis/pdf/window.py:58-69]().
*   `_build_processing_windows`: Computes a stable list of `_ProcessingWindow` segments covering closed page ranges `[start, end]` [mineru/backend/analysis/pdf/window.py:82-97]().
*   `process_pdf_windows`: Iterates through each window, loads page images, extracts geometry, runs layout/OCR/MFR tasks, and releases temporary arrays between windows [mineru/backend/analysis/pdf/window.py:122-196]().

Title: PDF Windowed Processing Sequence
```mermaid
sequenceDiagram
    participant PA as "doc_analyze"
    participant WP as "process_pdf_windows"
    participant WT as "_ProcessingWindow"
    participant CL as "_close_images"

    PA->>WP: "Run windowed pipeline"
    WP->>WT: "_build_processing_windows()"
    loop For each processing window
        Note over WP: Load images, extract text & layout
        WP->>CL: "_close_images()"
    end
```
Sources: [mineru/backend/analyze.py:32-142](), [mineru/backend/analysis/pdf/window.py:58-131]()

---

## Native Text Extraction & Script Detection

When processing text in `txt` mode, the pipeline extracts character geometry and text spans directly from the PDF structure rather than relying solely on OCR [mineru/backend/analysis/pdf/text/native.py:72-176]().

*   `txt_spans_extract`: Checks the page character count against `MAX_NATIVE_TEXT_CHARS_PER_PAGE` (65,535). If exceeded, it falls back to post-OCR execution [mineru/backend/analysis/pdf/text/native.py:86-97]().
*   **Vertical vs Horizontal Spans**: Analyzes span dimensions relative to the median span height. Vertical spans (where height exceeds width and median height significantly by a factor of 2.3) are filled directly from matching PDF lines [mineru/backend/analysis/pdf/text/native.py:147-179]().
*   **Character Filling & Script Detection**: Horizontal text spans are populated via character processing utilities, using tight bounding boxes and character origins to classify script roles and reconstruct formatting [mineru/backend/analysis/pdf/text/native.py:99-129]().

Title: Native Text Extraction and Script Detection Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        EA["Native_Span_Extractor"]
        SF["Vertical_Span_Handler"]
        CF["Line_Character_Provider"]
    end

    subgraph "Code_Entity_Space"
        EA1["txt_spans_extract"]
        SF1["vertical_spans"]
        CF1["get_lines_from_chars"]
    end

    EA --- EA1
    SF --- SF1
    CF --- CF1

    EA1 -->|"filters heights"| SF1
    EA1 -->|"retrieves lines via"| CF1
```
Sources: [mineru/backend/analysis/pdf/text/native.py:72-179]()

---

## Text Styles, Links & Evidence

The pipeline incorporates text evidence processing to attach formatting styles (bold, italic, underline, strikethrough), hyperlinks, and dehyphenation markers to extracted spans [mineru/backend/analysis/pdf/text/content.py:11-13](), [tests/unittest/test_pdf_text_styles.py:58-168]().

*   `prepare_text_evidence`: Extracts page text geometry, style lines, and link lines from the PDF document [mineru/backend/analysis/pdf/text/content.py:11](), [tests/unittest/test_pdf_text_styles.py:91-93]().
*   `_fill_window_block_content_and_lines`: Combines native text spans, inline formulas, and OCR results, applying style and link evidence to generate structured block content [mineru/backend/analysis/pdf/text/content.py:11-39](), [tests/unittest/test_pdf_text_styles.py:153-163]().

Sources: [mineru/backend/analysis/pdf/text/content.py:11-39](), [tests/unittest/test_pdf_text_styles.py:58-168]()

---

## Table Region Handling & Native Priority

Table regions detected in PDF layouts undergo specialized processing to reconcile native text with structural table recovery [mineru/backend/analysis/pdf/tables.py:97-161]().

*   `_apply_native_txt_table_priority`: Evaluates table candidates in medium/high effort modes. If a table region contains clean vector grid data and lacks complex intersecting elements (like code, image, or chart blocks), it prioritizes native table extraction via `recover_table_region` [mineru/backend/analysis/pdf/tables.py:13-14](), [tests/unittest/test_native_pdf_table_pipeline.py:69-154]().
*   **Internal Cleanup**: Removes redundant internal text blocks (`_remove_native_table_internal_text_blocks`) and formula layout items that have been fully absorbed into the recovered HTML table structure [mineru/backend/analysis/pdf/tables.py:132-170]().

Sources: [mineru/backend/analysis/pdf/tables.py:13-170](), [tests/unittest/test_native_pdf_table_pipeline.py:69-154]()

---

## Formula Handling & Normalization

Formulas are processed alongside text spans using specialized detection and recognition routines [mineru/backend/analysis/pdf/window.py:188-196]().

*   `_build_pdf_text_line_spans` and `_build_page_text_formula_spans`: Coordinate formula bounding boxes and inline equation extractions [mineru/backend/analysis/pdf/text/content.py:69-148]().
*   `_normalize_pdf_model_list`: Normalizes output model lists by filtering invalid blocks, preserving angle metadata, and applying layout title splits (`_apply_layout_title_split`, assigning global document titles as level 1 and paragraph titles starting at level 2) [mineru/backend/analysis/pdf/normalization.py:44-65](), [mineru/backend/analysis/pdf/normalization.py:121-155]().

Sources: [mineru/backend/analysis/pdf/window.py:188-196](), [mineru/backend/analysis/pdf/text/content.py:69-148](), [mineru/backend/analysis/pdf/normalization.py:44-155]()

---

## Memory Lifecycle & Resource Cleanup

To ensure stability during heavy document parsing, the PDF pipeline implements rigorous memory lifecycle management [mineru/backend/analysis/pdf/window.py:27]().

*   `_close_images`: Iterates through window image dictionaries to explicitly close PIL image instances, preventing file descriptor leaks even when exceptions occur [mineru/backend/analysis/pdf/window.py:122-131]().
*   **Heap Trimming**: `trim_process_heap` is invoked during window transitions and document teardowns to release cached memory back to the system [mineru/backend/analysis/pdf/window.py:27]().

Sources: [mineru/backend/analysis/pdf/window.py:27](), [mineru/backend/analysis/pdf/window.py:122-131]()

---

# Page: Non-PDF & Flash Format Support

# Non-PDF & Flash Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/pr5389/table-links.docx](tests/fixtures/pr5389/table-links.docx)
- [tests/fixtures/pr5389/table-links.pptx](tests/fixtures/pr5389/table-links.pptx)
- [tests/unittest/_ooxml_mtef_test_utils.py](tests/unittest/_ooxml_mtef_test_utils.py)
- [tests/unittest/test_flash_epub.py](tests/unittest/test_flash_epub.py)
- [tests/unittest/test_flash_html.py](tests/unittest/test_flash_html.py)
- [tests/unittest/test_flash_legacy_doc.py](tests/unittest/test_flash_legacy_doc.py)
- [tests/unittest/test_flash_legacy_ppt.py](tests/unittest/test_flash_legacy_ppt.py)
- [tests/unittest/test_flash_legacy_xls.py](tests/unittest/test_flash_legacy_xls.py)
- [tests/unittest/test_flash_odf.py](tests/unittest/test_flash_odf.py)
- [tests/unittest/test_flash_ofd.py](tests/unittest/test_flash_ofd.py)
- [tests/unittest/test_flash_ooxml_mtef.py](tests/unittest/test_flash_ooxml_mtef.py)
- [tests/unittest/test_flash_rtf.py](tests/unittest/test_flash_rtf.py)
- [tests/unittest/test_office_table_links_integration.py](tests/unittest/test_office_table_links_integration.py)

</details>



## Purpose and Scope

MinerU provides high-performance parsing for non-PDF and flash-tier formats, including HTML, MHTML, EPUB, ODF (`.odt`, `.ods`, `.odp`), RTF, OFD, legacy Office (`.doc`, `.xls`, `.ppt`), modern OOXML documents (`.docx`, `.xlsx`, `.pptx`), mathematical formulas via MTEF, and delimited text (`.csv`, `.tsv`) [tests/unittest/test_flash_epub.py:36-87](), [tests/unittest/test_flash_odf.py:38-60](), [tests/unittest/test_flash_ooxml_mtef.py:17-39]().

Unlike the heavy vision pipeline used for scanned or complex image-based PDFs—which requires layout detection, deep learning models, and OCR—flash-tier formats leverage deterministic structural parsers and native text extraction. Through the architectural boundary defined with `docvortex` native analyzers, these formats bypass heavy model initialization, achieving rapid parsing speeds while emitting strict Schema 2.0 Middle JSON (`mineru/types.py`) [tests/unittest/test_flash_html.py:70-116](), [tests/unittest/test_flash_epub.py:36-87]().

Sources: [tests/unittest/test_flash_html.py:70-116](), [tests/unittest/test_flash_epub.py:36-87](), [tests/unittest/test_flash_odf.py:38-60](), [tests/unittest/test_flash_ooxml_mtef.py:17-39]()

---

## Architecture & Fast-Path Routing

When a document is submitted to MinerU via the public parser API `parse()` [tests/unittest/test_flash_legacy_doc.py:30-39]() or the unified analysis facade `doc_analyze()` [tests/unittest/test_flash_html.py:70-87](), the system determines whether to execute the vision-based PDF pipeline or invoke the **flash mode** native analyzers. Non-PDF files automatically coerce their execution tier to `flash` and bypass heavy vision tasks [tests/unittest/test_flash_html.py:90-94](), [tests/unittest/test_flash_odf.py:57-58]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how external document formats enter the MinerU parsing stack from Natural Language Space and get dispatched to `docvortex` native analyzers via content-based and extension-based detection fast paths in Code Entity Space.

**Flash Format Dispatch & Analysis Pipeline**
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        E1["UserDocumentBytesOrPath"]
        E2["FlashTierRequest"]
    end

    subgraph CodeEntitySpace
        DP["mineru.parser.parse"]
        MU["mineru.backend.analyze.doc_analyze"]
        AM["mineru.backend.analyze.aio_doc_analyze"]
    end

    subgraph NativeAnalyzers
        HM["docvortex.analyzers.native.HtmlModel"]
        EM["docvortex.analyzers.native.EpubModel"]
        OFM["docvortex.analyzers.native.OfdModel"]
        ODFM["docvortex.analyzers.native.OdtModel/OdsModel/OdpModel"]
        RTFM["docvortex.analyzers.native.office.rtf.converter.RtfModelConverter"]
        LDM["docvortex.analyzers.native.office.legacy.DocModel"]
        LXM["docvortex.analyzers.native.office.legacy.XlsModel"]
        LPM["docvortex.analyzers.native.office.legacy.PptModel"]
        OXM["docvortex.analyzers.native.office.ooxml.OOXMLModel"]
    end

    E1 --> DP
    DP --> MU
    E2 --> MU
    MU --> AM
    AM --> HM
    AM --> EM
    AM --> OFM
    AM --> ODFM
    AM --> RTFM
    AM --> LDM
    AM --> LXM
    AM --> LPM
    AM --> OXM
```
Sources: [tests/unittest/test_flash_html.py:87-88](), [tests/unittest/test_flash_odf.py:38-53](), [tests/unittest/test_flash_epub.py:40-46](), [tests/unittest/test_flash_rtf.py:32-37](), [tests/unittest/test_flash_legacy_doc.py:18-19](), [tests/unittest/test_flash_legacy_xls.py:22-23](), [tests/unittest/test_flash_legacy_ppt.py:17-18](), [tests/unittest/test_flash_ooxml_mtef.py:28-30]()

---

## Content Detection & Fast Paths

Flash-format parsers employ strong content inspection before relying solely on file extensions. This prevents malicious or mislabeled files (e.g., a plain CSV renamed to `.epub` or `.odt`) from bypassing validation.

1.  **Byte & Path Sniffing**: `guess_suffix_by_bytes` and `guess_suffix_by_path` analyze magic numbers and structure signatures [tests/unittest/test_flash_epub.py:131-137](), [tests/unittest/test_flash_ofd.py:46-48]().
2.  **Fake Package Rejection**: If a file extension claims to be an EPUB, ODF, or structured package (`.epub`, `.odt`, `.ods`, `.odp`, `.ofd`) but lacks the required internal ZIP layout or XML namespaces, a `ValueError("Unsupported file type")` is raised immediately [tests/unittest/test_flash_odf.py:61-68](), [tests/unittest/test_flash_epub.py:139-144]().
3.  **Strict Parameter Validation**: Non-PDF formats do not support partial page ranges (e.g., `page_range="2-5"`). Requesting a page range on a non-PDF document raises an `InvalidRequestError` with code `page_range_invalid` [tests/unittest/test_flash_epub.py:89-100](), [tests/unittest/test_flash_rtf.py:65-68]().

Sources: [tests/unittest/test_flash_epub.py:131-144](), [tests/unittest/test_flash_odf.py:61-68](), [tests/unittest/test_flash_epub.py:89-100](), [tests/unittest/test_flash_rtf.py:65-68](), [tests/unittest/test_flash_ofd.py:46-48]()

---

## Supported Flash Formats & Converters

### HTML Parsers (`HtmlModel`)
-   **Sanitization & Extraction**: Strips unsafe elements such as `<script>` and hidden blocks while preserving layout semantic tags (`<h1>`, `<p>`, `<table>`, `<pre>`, `<ol>`, `<ul>`) [tests/unittest/test_flash_html.py:72-85]().
-   **Resource Limits**: Enforces strict payload and depth limits via `HtmlResourceLimitError` to prevent resource exhaustion attacks from malformed or deeply nested HTML trees [tests/unittest/test_flash_html.py:21-22]().
-   **Semantic Static Parsing**: Powered by `docvortex` native static rendering, leveraging semantic structures for precise block recovery without executing scripts or launching browser runtimes [tests/unittest/test_flash_html.py:90-117]().

### EPUB Parser (`EpubModel`)
-   **Spine Alignment**: Traverses the OPF manifest and spine to extract sequential chapters and sections as ordered document pages [tests/unittest/test_flash_epub.py:38-42]().
-   **Metadata Extraction**: Extracts titles, authors, subjects, and keywords directly from container metadata [tests/unittest/test_flash_epub.py:146-161]().

### ODF Parsers (`OdtModel`, `OdsModel`, `OdpModel`)
-   **OpenDocument Formats**: Parses text documents (`.odt`), spreadsheets (`.ods`), and presentations (`.odp`) into standardized block trees [tests/unittest/test_flash_odf.py:38-49]().
-   **Metadata Bounds**: Enforces strict bounds on metadata page statistics to prevent malicious inflation. For example, ODT metadata page counts are bounded by `MAX_ODT_METADATA_PAGE_COUNT = 10_000` [tests/unittest/test_flash_odf.py:93-109]().

### OFD Parser (`OfdModel`)
-   **Open Fixed-layout Document**: Native support for Chinese national standard electronic document format (OFD) via `detect_ofd` and `OfdModel`, parsing page XML contents, graphical text objects, and bounding boxes [tests/unittest/test_flash_ofd.py:40-64]().

### RTF & Legacy Office Converters
-   **Rich Text Format (`.rtf`)**: Parses font tables, color tables, and control words using `extract_rtf_metadata`, extracting semantic headings, footnotes, and embedded images [tests/unittest/test_flash_rtf.py:32-56](), [tests/unittest/test_flash_rtf.py:78-94]().
-   **Legacy Binaries (`.doc`, `.xls`, `.ppt`)**: Processed via dedicated extraction adapters that convert legacy binary structures into compatible block representations [tests/unittest/test_flash_legacy_doc.py:14-27](), [tests/unittest/test_flash_legacy_xls.py:18-33](), [tests/unittest/test_flash_legacy_ppt.py:13-30]().

### OOXML & MTEF Formula Handling
-   **Modern Office (`.docx`, `.pptx`, `.xlsx`)**: Leverages OpenXML XML structures for fast parsing [tests/unittest/test_flash_ooxml_mtef.py:17-39]().
-   **MTEF Formulas**: Mathematical equations encoded via MathType/Equation OLE objects are translated into LaTeX strings and embedded as `EQUATION` blocks [tests/unittest/test_flash_ooxml_mtef.py:17-39](). The `_ooxml_mtef_test_utils.py` module contains utilities for constructing OOXML packages with embedded MTEF objects [tests/unittest/_ooxml_mtef_test_utils.py:1-753]().

Sources: [tests/unittest/test_flash_html.py:21-22](), [tests/unittest/test_flash_html.py:72-117](), [tests/unittest/test_flash_epub.py:38-42](), [tests/unittest/test_flash_epub.py:146-161](), [tests/unittest/test_flash_odf.py:38-49](), [tests/unittest/test_flash_odf.py:93-109](), [tests/unittest/test_flash_ofd.py:40-64](), [tests/unittest/test_flash_rtf.py:32-56](), [tests/unittest/test_flash_rtf.py:78-94](), [tests/unittest/test_flash_legacy_doc.py:14-27](), [tests/unittest/test_flash_legacy_xls.py:18-33](), [tests/unittest/test_flash_legacy_ppt.py:13-30](), [tests/unittest/test_flash_ooxml_mtef.py:17-39](), [tests/unittest/_ooxml_mtef_test_utils.py:1-753]()

---

## Asset Resolution & Resource Safeguards

Flash-tier parsers handle embedded media and external assets through strict materialization boundaries:

1.  **Asset Materialization**: When export functions are invoked, images and external assets referenced in HTML, EPUB, or Office files are materialized via export helpers [tests/unittest/test_flash_rtf.py:71-75]().
2.  **Base64 vs. File Storage**: Inline base64 assets or remote URLs are resolved and normalized. For non-PDF outputs, payloads are written out to dedicated asset directories alongside `middle_json.json`, `markdown.md`, and `structured_content.json` [tests/unittest/test_flash_html.py:118-132](), [tests/unittest/test_flash_rtf.py:71-75]().
3.  **Doclib Integration**: The document library (`mineru.doclib`) intercepts non-PDF ingestion, computes SHA-256 hashes via `ParseService`, records file types, and establishes single-page or spine-aligned page counts without triggering heavy OCR workers [tests/unittest/test_flash_odf.py:130-158](), [tests/unittest/test_flash_rtf.py:96-133]().

### Document Library Ingestion & Metadata Mapping

The following diagram bridges conceptual document storage requirements to concrete classes and functions in Code Entity Space (`ParseService`, `DatabaseManager`, `extract_metadata`, `extract_rtf_metadata`).

**Doclib Flash Ingestion Pipeline**
```mermaid
graph TD
    subgraph ConceptualDocumentSpace
        DS["RawSourceFile"]
        Meta["DocumentMetadata"]
    end

    subgraph CodeEntitySpace
        PS["mineru.doclib.services.parse_execution_svc.ParseExecutionService"]
        EM["mineru.doclib.core.file_io.extract_metadata"]
        ERM["docvortex.analyzers.native.office.rtf.converter.extract_rtf_metadata"]
        DM["mineru.doclib.core.db.DatabaseManager"]
        FTS["mineru.doclib.core.fts.FTSManager"]
    end

    subgraph StorageEntitySpace
        DocsTable["docsTable"]
        ParsesTable["parsesTable"]
    end

    DS --> PS
    PS --> EM
    PS --> ERM
    PS --> DM
    PS --> FTS
    EM --> DocsTable
    ERM --> DocsTable
    DM --> ParsesTable
```
Sources: [tests/unittest/test_flash_odf.py:130-158](), [tests/unittest/test_flash_rtf.py:78-94](), [tests/unittest/test_flash_rtf.py:96-133]()

---

# Page: Post-Processing & LLM-Aided Refinement

# Post-Processing & LLM-Aided Refinement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/middle-json/README.md](docs/next/middle-json/README.md)
- [docs/next/middle-json/envelope.md](docs/next/middle-json/envelope.md)
- [mineru/backend/postprocess/__init__.py](mineru/backend/postprocess/__init__.py)
- [mineru/backend/postprocess/legacy_schema_adapter.py](mineru/backend/postprocess/legacy_schema_adapter.py)
- [mineru/backend/postprocess/llm_aided.py](mineru/backend/postprocess/llm_aided.py)
- [mineru/backend/postprocess/llm_client.py](mineru/backend/postprocess/llm_client.py)
- [mineru/backend/postprocess/llm_report.py](mineru/backend/postprocess/llm_report.py)
- [mineru/backend/postprocess/table_merge/llm_cell_merge.py](mineru/backend/postprocess/table_merge/llm_cell_merge.py)
- [mineru/backend/postprocess/title_leveling.py](mineru/backend/postprocess/title_leveling.py)
- [mineru/render/structured_content.py](mineru/render/structured_content.py)
- [tests/unittest/test_backend_architecture.py](tests/unittest/test_backend_architecture.py)
- [tests/unittest/test_docvortex_protocol.py](tests/unittest/test_docvortex_protocol.py)
- [tests/unittest/test_legacy_schema_adapter.py](tests/unittest/test_legacy_schema_adapter.py)
- [tests/unittest/test_llm_aided_postprocess.py](tests/unittest/test_llm_aided_postprocess.py)
- [tests/unittest/test_llm_shared_row_span_merge.py](tests/unittest/test_llm_shared_row_span_merge.py)
- [tests/unittest/test_model_json.py](tests/unittest/test_model_json.py)

</details>



This page covers the post-processing and refinement subsystem located in `mineru/backend/postprocess`. This module handles legacy middle JSON conversion, legacy schema adaptation, deterministic title/table structuring, and asynchronous LLM-aided post-processing features such as title leveling and cross-page table cell merging [mineru/backend/postprocess/__init__.py:1-4](), [mineru/backend/postprocess/llm_aided.py:1-17]().

---

## 1. Legacy Middle JSON Conversion & Envelope Adaptation

When interacting with older document persistence stores or legacy JSON exports (such as MinerU 3.4.5 `pdf_info` or schema 1.0/2.0 payloads), MinerU uses dedicated compatibility readers to construct in-memory Middle JSON structures without mutating source files or performing full re-parses [mineru/backend/postprocess/legacy_middle_json.py:2-5](). The compatibility logic is confined to the Doclib's persistent cache reading boundary [docs/next/middle-json/envelope.md:49-57]().

### Key Functions and Migration Logic
- `read_legacy_middle_json(payload)`: Inspects the payload for a `schema` key; if absent, it routes older formats based on `pdf_info` or `schema_version` [mineru/backend/postprocess/legacy_middle_json.py:105-127]().
- `_read_legacy_345(...)`: Converts older 3.4.5 layout formats into raw `ModelJson` before applying deterministic post-processing [mineru/backend/postprocess/legacy_middle_json.py:65-90]().
- `_read_legacy_v2(...)`: Processes older schema 2.0 payloads by preserving existing page trees and metadata without re-executing structural analysis [mineru/backend/postprocess/legacy_middle_json.py:92-102]().

Title: Legacy Middle JSON Reading Flow
```mermaid
graph TD
    InputPayload[""dict[str, Any] (Cached Middle JSON)""] --> CheckSchema{"Has 'schema' key?"}
    CheckSchema -->|Yes| CurrentReader[""MiddleJson.from_dict()""]
    CheckSchema -->|No| CheckPdfInfo{"Has 'pdf_info' or 'schema_version=1.0'?"}
    CheckPdfInfo -->|Yes| Read345[""mineru.backend.postprocess.legacy_middle_json._read_legacy_345()""]
    CheckPdfInfo -->|No| CheckV2{"Has 'schema_version=2.0'?"}
    CheckV2 -->|Yes| ReadV2[""mineru.backend.postprocess.legacy_middle_json._read_legacy_v2()""]
    CheckV2 -->|No| Fail[""Explicitly Fail (Mixed, Unknown, Corrupted)""]
    CurrentReader --> OutputMiddleJson[""Current MiddleJson""]
    Read345 --> OutputMiddleJson
    ReadV2 --> OutputMiddleJson
```

Sources:
[mineru/backend/postprocess/legacy_middle_json.py:2-5]()
[mineru/backend/postprocess/legacy_middle_json.py:65-90]()
[mineru/backend/postprocess/legacy_middle_json.py:92-102]()
[mineru/backend/postprocess/legacy_middle_json.py:105-127]()
[docs/next/middle-json/envelope.md:49-57]()

---

## 2. Legacy Schema Adaptation (`legacy_schema_adapter.py`)

The legacy schema adapter translates single-page dictionaries containing `preproc_blocks`, `para_blocks`, and `discarded_blocks` into raw model block lists compatible with current model parsers [mineru/backend/postprocess/legacy_schema_adapter.py:2-8]().

### Key Functions
- `legacy_page_to_model_list(page: dict[str, Any]) -> list[dict[str, Any]]`: Defined in [mineru/backend/postprocess/legacy_schema_adapter.py:98-123](), extracts page dimensions via `_parse_page_size` [mineru/backend/postprocess/legacy_schema_adapter.py:126-136]() and flattens legacy block groupings.
- `_collect_blocks(...)`: Defined in [mineru/backend/postprocess/legacy_schema_adapter.py:154-187](), recursively traverses visual parent blocks (`image`, `table`, `chart`, `code`) and assigns synthetic group bounding boxes when explicit dimensions are missing [mineru/backend/postprocess/legacy_schema_adapter.py:139-152]().

Sources:
[mineru/backend/postprocess/legacy_schema_adapter.py:2-8]()
[mineru/backend/postprocess/legacy_schema_adapter.py:98-123]()
[mineru/backend/postprocess/legacy_schema_adapter.py:126-136]()
[mineru/backend/postprocess/legacy_schema_adapter.py:139-152]()
[mineru/backend/postprocess/legacy_schema_adapter.py:154-187]()

---

## 3. Title Leveling (`title_leveling.py`)

Title leveling refines hierarchical document outlines by analyzing `DocTitleBlock` and `ParagraphTitleBlock` elements [mineru/backend/postprocess/title_leveling.py:2-10]().

### Implementation Details
- `_collect_paragraph_title_groups(pages)`: Partitions paragraph titles into non-empty sequential groups separated by document title boundaries [mineru/backend/postprocess/title_leveling.py:19-34]().
- `apply_llm_title_leveling(pages, client, *, report)`: Submits each title group asynchronously to the LLM client, validates the returned index-to-level mapping via `_validate_title_levels`, and writes back assigned levels (`block.level = max(2, levels[index])`) [mineru/backend/postprocess/title_leveling.py:70-122]().

Sources:
[mineru/backend/postprocess/title_leveling.py:2-10]()
[mineru/backend/postprocess/title_leveling.py:19-34]()
[mineru/backend/postprocess/title_leveling.py:70-122]()

---

## 4. Cross-Page Table Cell Merging (`table_merge/llm_cell_merge.py`)

This module analyzes split table boundaries across page breaks to determine whether adjacent boundary cells should be merged [mineru/backend/postprocess/table_merge/llm_cell_merge.py:2-15]().

### Key Functions
- `_find_continued_table_pairs(pages)`: Locates adjacent page pairs containing table blocks flagged with `continues_prev=True` [mineru/backend/postprocess/table_merge/llm_cell_merge.py:54-72]().
- `_prepare_cell_merge_candidate(previous_table, current_table)`: Extracts HTML table bodies, builds table states, detects repeated headers, and generates comparable row rendered cell segments [mineru/backend/postprocess/table_merge/llm_cell_merge.py:148-182]().
- `apply_llm_cross_page_cell_merge(...)`: Coordinates LLM evaluation of boundary rows, verifying semantic continuity and shared row-span groups [mineru/backend/postprocess/table_merge/llm_cell_merge.py:1-294]().

Sources:
[mineru/backend/postprocess/table_merge/llm_cell_merge.py:2-15]()
[mineru/backend/postprocess/table_merge/llm_cell_merge.py:54-72]()
[mineru/backend/postprocess/table_merge/llm_cell_merge.py:148-182]()
[mineru/backend/postprocess/table_merge/llm_cell_merge.py:1-294]()

---

## 5. LLM Client & Aided Post-Processing Orchestration

The LLM-aided subsystem coordinates asynchronous enhancement requests, rate limiting, and failure reporting [mineru/backend/postprocess/llm_aided.py:2-17]().

### Key Classes and Functions
- `LLMAidedClient`: Manages an underlying `AsyncOpenAI` instance wrapped with a `asyncio.Semaphore` (`max_concurrency`) [mineru/backend/postprocess/llm_client.py:23-44]() and handles JSON repair (`json_repair.loads`) [mineru/backend/postprocess/llm_client.py:85]() and thinking prefix removal (`</think>`) [mineru/backend/postprocess/llm_client.py:129-130]().
- `apply_llm_aided_postprocess` / `aio_apply_llm_aided_postprocess`: Entry points that resolve active features based on configuration and full-document flags before dispatching concurrent tasks [mineru/backend/postprocess/llm_aided.py:19-128]().
- `LLMAidedReport` / `LLMFeatureReport`: Track successful, failed, and pending candidate operations for telemetry and timeout logging [mineru/backend/postprocess/llm_report.py:7-29]().

Sources:
[mineru/backend/postprocess/llm_aided.py:2-17]()
[mineru/backend/postprocess/llm_aided.py:19-128]()
[mineru/backend/postprocess/llm_client.py:23-44]()
[mineru/backend/postprocess/llm_client.py:85]()
[mineru/backend/postprocess/llm_client.py:129-130]()
[mineru/backend/postprocess/llm_report.py:7-29]()

---

## 6. Architecture & Code Entity Mapping

The post-processing subsystem bridges raw structural outputs and enhanced semantic representations via specific utility modules and asynchronous runners.

Title: Post-Processing Data Flow and Code Entity Mapping
```mermaid
graph TD
    LegacyInput[""Legacy Middle JSON / Schema 1.0/2.0 Payload""] --> ReadLegacy[""mineru.backend.postprocess.legacy_middle_json.read_legacy_middle_json()""]
    LegacyPage[""Legacy Single-Page Dict (3.4.5 format)""] --> AdaptPage[""mineru.backend.postprocess.legacy_schema_adapter.legacy_page_to_model_list()""]
    
    ReadLegacy --> AdaptPage
    AdaptPage --> RawModel[""docvortex.schema.ModelJson""]
    RawModel --> MiddleJson[""docvortex.schema.MiddleJson""]

    MiddleJson --> Orchestrator[""mineru.backend.postprocess.llm_aided.aio_apply_llm_aided_postprocess()""]
    Orchestrator --> TitleTask[""mineru.backend.postprocess.title_leveling.apply_llm_title_leveling()""]
    Orchestrator --> CellMergeTask[""mineru.backend.postprocess.table_merge.llm_cell_merge.apply_llm_cross_page_cell_merge()""]
    
    TitleTask --> LLMClient[""mineru.backend.postprocess.llm_client.LLMAidedClient.request_validated_json()""]
    CellMergeTask --> LLMClient
    
    LLMClient --> FinalMiddleJson[""Refined MiddleJson""]
```

Sources:
[mineru/backend/postprocess/legacy_middle_json.py:105-127]()
[mineru/backend/postprocess/legacy_schema_adapter.py:98-123]()
[mineru/backend/postprocess/llm_aided.py:107-128]()
[mineru/backend/postprocess/title_leveling.py:93-122]()
[mineru/backend/postprocess/table_merge/llm_cell_merge.py:1-294]()
[mineru/backend/postprocess/llm_client.py:45-52]()

---

# Page: Model Subsystems

# Model Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/cli/mineru-kit-models.md](docs/next/cli/mineru-kit-models.md)
- [docs/next/decisions/0025-model-download-local-dir.md](docs/next/decisions/0025-model-download-local-dir.md)
- [mineru/model/_download_manifest.py](mineru/model/_download_manifest.py)
- [mineru/model/_manifest_upgrade.py](mineru/model/_manifest_upgrade.py)
- [mineru/model/download.py](mineru/model/download.py)
- [mineru/model/registry.py](mineru/model/registry.py)
- [mineru/model/runtime/__init__.py](mineru/model/runtime/__init__.py)
- [mineru/model/runtime/hybrid.py](mineru/model/runtime/hybrid.py)
- [mineru/model/runtime/onnx.py](mineru/model/runtime/onnx.py)
- [mineru/model/table/rec/slanet_plus/table_structure_utils.py](mineru/model/table/rec/slanet_plus/table_structure_utils.py)
- [mineru/model/table/rec/unet_table/utils.py](mineru/model/table/rec/unet_table/utils.py)
- [tests/unittest/test_directml_runtime.py](tests/unittest/test_directml_runtime.py)
- [tests/unittest/test_model_file_manifest.py](tests/unittest/test_model_file_manifest.py)
- [tests/unittest/test_model_manifest_upgrade.py](tests/unittest/test_model_manifest_upgrade.py)
- [tests/unittest/test_model_readiness.py](tests/unittest/test_model_readiness.py)
- [tests/unittest/test_models_download_utils.py](tests/unittest/test_models_download_utils.py)
- [tests/unittest/test_modelscope_revision.py](tests/unittest/test_modelscope_revision.py)
- [tests/unittest/test_table_onnx_runtime.py](tests/unittest/test_table_onnx_runtime.py)

</details>



MinerU utilizes a collection of specialized machine learning models to perform document decomposition and understanding. These models are organized under `mineru/model/` and are managed as atomic units, supporting independent ONNX and PyTorch backends, hardware device detection, memory management, and multi-engine VLM execution.

This page provides a high-level overview of the model subsystems and their orchestration. For deep technical details, refer to the child pages linked throughout this document.

## Subsystem Architecture & Registry Flow

The following diagram maps user configurations and environment probes to concrete code entities responsible for selecting model repositories and resolving model backends.

Title: "Model Registry and Runtime Resolution Architecture"
```mermaid
graph TD
    ConfigInput["User Configuration or Environment Variables"] --> BackendResolver["small_model_repo() mineru/model/registry.py"]
    BackendResolver --> SmallRepo["MINERU_4_MODELS_ONNX mineru/model/registry.py"]
    BackendResolver --> TorchRepo["MINERU_4_MODELS_TORCH mineru/model/registry.py"]
    VLMSelector["vlm_model_repo() mineru/model/registry.py"] --> VLMRepo["MINERU_2_5_PRO_2605_1_2B_GGUF mineru/model/registry.py"]
    SmallRepo --> LayoutOnnx["PPDocLayoutV2LayoutModelONNX mineru/model/layout/pp_doclayout_v2_onnx.py"]
    TorchRepo --> LayoutTorch["PPDocLayoutV2LayoutModel mineru/model/layout/pp_doclayoutv2.py"]
```
Sources: [mineru/model/registry.py:15-113](), [mineru/model/layout/pp_doclayoutv2.py:54-92](), [mineru/model/layout/pp_doclayout_v2_onnx.py:33-78]()

## Model Registry, Runtime, Device & Memory Management

The `mineru/model/registry.py` module defines model repository wrappers such as `MINERU_4_MODELS_TORCH`, `MINERU_4_MODELS_ONNX`, `MINERU_2_5_PRO_2605_1_2B`, and `MINERU_2_5_PRO_2605_1_2B_GGUF` [mineru/model/registry.py:15-84](). These map deployment tiers and engine choices to concrete remote repositories and paths.

Device detection, backend selection, and memory management handle platform-specific hardware adapters, ONNX session creation (`ort_session`), and memory budgeting across PyTorch and ONNX runtimes.

Sources: [mineru/model/registry.py:15-84](), [mineru/model/layout/pp_doclayout_v2_onnx.py:24-69]()

## Model Families Overview

The execution flow branches from layout detection into specialized atomic models for table recognition, OCR, formula recognition, and VLM processing.

Title: "Model Family Code Entity Mapping"
```mermaid
graph TD
    RawImage["Raw Document Page Image"] --> LayoutModel["PPDocLayoutV2LayoutModelONNX mineru/model/layout/pp_doclayout_v2_onnx.py"]
    LayoutModel --> PostProcessor["PPDocLayoutV2PostProcessor mineru/model/layout/pp_doclayout_v2_base.py"]
    PostProcessor --> FormulaDecode["UniMERNetImgDecode mineru/model/mfr/pp_formulanet/processors.py"]
    PostProcessor --> FormulaHead["AttentionMaskConverter mineru/model/_internal/pytorchocr/modeling/heads/rec_formulanet_head.py"]
    PostProcessor --> Backbone["DiverseBranchBlock mineru/model/_internal/pytorchocr/modeling/backbones/rec_pphgnetv2.py"]
```
Sources: [mineru/model/layout/pp_doclayout_v2_base.py:132-168](), [mineru/model/layout/pp_doclayout_v2_onnx.py:33-44](), [mineru/model/mfr/pp_formulanet/processors.py:17-50](), [mineru/model/_internal/pytorchocr/modeling/backbones/rec_pphgnetv2.py:193-230](), [mineru/model/_internal/pytorchocr/modeling/heads/rec_ppformulanet_head.py:43-68]()

### 3.1. Layout Detection & Model Runtime
Layout analysis uses PP-DocLayoutV2 (supporting both PyTorch `PPDocLayoutV2LayoutModel` [mineru/model/layout/pp_doclayoutv2.py:54-92]() and ONNX `PPDocLayoutV2LayoutModelONNX` [mineru/model/layout/pp_doclayout_v2_onnx.py:33-78]() variants) via model registry paths [mineru/model/registry.py:23,50-51](). It detects functional bounding boxes, reading order sequences, and structure tags across various hardware targets, sharing post-processing logic in `PPDocLayoutV2PostProcessor` [mineru/model/layout/pp_doclayout_v2_base.py:132-168]().

For details, see [Layout Detection & Model Runtime](#3.1).

Sources: [mineru/model/registry.py:23,50-51](), [mineru/model/layout/pp_doclayoutv2.py:54-92](), [mineru/model/layout/pp_doclayout_v2_base.py:132-168](), [mineru/model/layout/pp_doclayout_v2_onnx.py:33-78]()

### 3.2. Table Recognition
Table structure recognition utilizes a dual-path approach: wired tables are processed via UNet-based models (`unet_structure`), while wireless tables use SlanetPlus variants (`slanet_plus`). Table classification and orientation correction are handled by dedicated table classifiers (`paddle_table_cls`) registered in model definitions [mineru/model/registry.py:27-29,60-62]().

For details, see [Table Recognition](#3.2).

Sources: [mineru/model/registry.py:27-29,60-62]()

### 3.3. OCR Engine
Text recognition is powered by the PaddleOCR-to-PyTorch port under `mineru/model/_internal/pytorchocr` and PP-OCRv6 ONNX models defined in the registry (`ocr_det`, `ocr_rec`, `seal_det`) [mineru/model/registry.py:52-57](). It handles batch detection and recognition, seal detection, and image warping.

For details, see [OCR Engine](#3.3).

Sources: [mineru/model/registry.py:52-57]()

### 3.4. Formula Recognition (MFD/MFR)
Mathematical formulas are recognized using UniMERNet and PP-FormulaNet variants (`pp_formulanet_plus_m_weights`, `pp_formulanet_plus_m_config`). The `UniMERNetImgDecode` class handles image preprocessing for these models, including cropping, resizing, and padding [mineru/model/mfr/pp_formulanet/processors.py:17-50](), alongside sequence and attention model outputs under `mineru/model/_internal/pytorchocr/modeling/heads/rec_ppformulanet_head.py` [mineru/model/_internal/pytorchocr/modeling/heads/rec_ppformulanet_head.py:43-68]().

For details, see [Formula Recognition (MFD/MFR)](#3.4).

Sources: [mineru/model/mfr/pp_formulanet/processors.py:17-50](), [mineru/model/_internal/pytorchocr/modeling/heads/rec_ppformulanet_head.py:43-68]()

### 3.5. VLM Models & Servers
Vision-Language Models (such as MinerU2.5-Pro) are orchestrated via `mineru/model/vlm` runtime and selector logic supporting backends like `llama.cpp` (GGUF), `vLLM`, `LMDeploy`, and `MLX`, mapped through repository configurations [mineru/model/registry.py:67-77,93-98]().

For details, see [VLM Models & Servers](#3.5).

Sources: [mineru/model/registry.py:67-77,93-98]()

---

# Page: Layout Detection & Model Runtime

# Layout Detection & Model Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/native-async-analysis.md](docs/native-async-analysis.md)
- [mineru/kit/commands/__init__.py](mineru/kit/commands/__init__.py)
- [mineru/model/layout/pp_doclayout_v2_base.py](mineru/model/layout/pp_doclayout_v2_base.py)
- [mineru/model/layout/pp_doclayout_v2_onnx.py](mineru/model/layout/pp_doclayout_v2_onnx.py)
- [mineru/model/layout/pp_doclayoutv2.py](mineru/model/layout/pp_doclayoutv2.py)
- [mineru/model/runtime/cpu_threads.py](mineru/model/runtime/cpu_threads.py)
- [mineru/model/runtime/execution.py](mineru/model/runtime/execution.py)
- [mineru/model/runtime/gpu.py](mineru/model/runtime/gpu.py)
- [mineru/model/runtime/hardware.py](mineru/model/runtime/hardware.py)
- [mineru/model/runtime/hardware_probe.py](mineru/model/runtime/hardware_probe.py)
- [mineru/model/runtime/hardware_system.py](mineru/model/runtime/hardware_system.py)
- [mineru/model/runtime/hardware_types.py](mineru/model/runtime/hardware_types.py)
- [mineru/model/runtime/onnx_calibration_cache.py](mineru/model/runtime/onnx_calibration_cache.py)
- [mineru/model/runtime/webgpu.py](mineru/model/runtime/webgpu.py)
- [mineru/model/runtime/windows_gpu.py](mineru/model/runtime/windows_gpu.py)
- [tests/fixtures/pp_doclayoutv2/demo2_page4.json](tests/fixtures/pp_doclayoutv2/demo2_page4.json)
- [tests/fixtures/pp_doclayoutv2/smac_1045h.json](tests/fixtures/pp_doclayoutv2/smac_1045h.json)
- [tests/unittest/test_gpu_memory.py](tests/unittest/test_gpu_memory.py)
- [tests/unittest/test_onnx_detection_batching.py](tests/unittest/test_onnx_detection_batching.py)
- [tests/unittest/test_onnx_model_stack.py](tests/unittest/test_onnx_model_stack.py)
- [tests/unittest/test_pdf_footnote_layout.py](tests/unittest/test_pdf_footnote_layout.py)
- [tests/unittest/test_pp_doclayoutv2_postprocess.py](tests/unittest/test_pp_doclayoutv2_postprocess.py)
- [tests/unittest/test_pp_doclayoutv2_thresholds.py](tests/unittest/test_pp_doclayoutv2_thresholds.py)
- [tests/unittest/test_torch_cpu_threads.py](tests/unittest/test_torch_cpu_threads.py)
- [tests/unittest/test_transformers5_models.py](tests/unittest/test_transformers5_models.py)
- [tests/unittest/test_webgpu_runtime.py](tests/unittest/test_webgpu_runtime.py)

</details>



This page details the implementation of layout detection via PP-DocLayoutV2 (supporting both PyTorch and ONNX inference runtimes), layout box post-processing, the model registry, backend selection logic, and device/memory management utilities located under `mineru/model/runtime` and `mineru/model/layout` [mineru/model/layout/pp_doclayoutv2.py:1-54](), [mineru/model/layout/pp_doclayoutv2.py:55-91](), [mineru/model/layout/pp_doclayout_v2_onnx.py:34-45]().

---

## 1. PP-DocLayoutV2 & Layout Post-Processing

The layout detection subsystem is anchored by **PP-DocLayoutV2**, which segments document pages into functional regions (e.g., text, tables, figures, formulas, headers, and footers) and computes reading order sequences. MinerU provides both a native PyTorch variant (`PPDocLayoutV2LayoutModel`) and an ONNX Runtime variant (`PPDocLayoutV2LayoutModelONNX`) [mineru/model/layout/pp_doclayoutv2.py:55-91](), [mineru/model/layout/pp_doclayout_v2_onnx.py:34-45]().

### PyTorch & ONNX Variants
- **PyTorch Variant**: Defined in `mineru/model/layout/pp_doclayoutv2.py` [mineru/model/layout/pp_doclayoutv2.py:55](). It leverages Hugging Face's `PPDocLayoutV2ForObjectDetection` [mineru/model/layout/pp_doclayoutv2.py:16]() with FP32 precision. To accommodate hardware runtimes like Apple Silicon (MPS) or Intel/Arc XPU that lack full `float64` trigonometric support, the `_CpuSinePositionEmbedding` wrapper computes sine position embeddings on the CPU before moving them to the target accelerator [mineru/model/layout/pp_doclayoutv2.py:36-53]().
- **ONNX Variant**: Implemented in `mineru/model/layout/pp_doclayout_v2_onnx.py`, optimized for lightweight CPU deployments or fast inference pipelines without full PyTorch model overheads using `onnxruntime` [mineru/model/layout/pp_doclayout_v2_onnx.py:34-80](). It uses fixed 800x800 BICUBIC input resizing with normalization factors and extracts reading order via `lexsort` directly from ONNX output tensors [mineru/model/layout/pp_doclayout_v2_onnx.py:43-48](), [mineru/model/layout/pp_doclayout_v2_onnx.py:124-155]().

### Post-Processing & Filtering
Layout post-processing refines raw bounding boxes through several cleaning rules defined in the shared base class `PPDocLayoutV2PostProcessor` [mineru/model/layout/pp_doclayout_v2_base.py:131-137]():
1. **Confidence Thresholding**: Detections below class-specific thresholds (e.g., `DEFAULT_CLASS_THRESHOLDS`) are filtered out [mineru/model/layout/pp_doclayout_v2_base.py:56-82](), [mineru/model/layout/pp_doclayoutv2.py:144-147](), [mineru/model/layout/pp_doclayout_v2_onnx.py:104-122]().
2. **Reading Order Generation**: Uses `_get_order_seqs` (in PyTorch) or lexsort (in ONNX) to compute reading sequence tokens and sorting indices [mineru/model/layout/pp_doclayoutv2.py:92-102](), [mineru/model/layout/pp_doclayout_v2_onnx.py:113-115]().
3. **Object Detection Post-Processing**: Handles box coordinate scaling, score thresholds, and top-k filtering [mineru/model/layout/pp_doclayoutv2.py:124-163](), [mineru/model/layout/pp_doclayout_v2_onnx.py:124-155]().

### Layout Detection Code Entity Mapping

Title: "Layout Detection Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Region Detection Inference"]
        B["Sine Position Embedding"]
        C["Object Post-Processor"]
        D["Reading Order Sequence"]
        E["ONNX Inference Session"]
    end

    subgraph "Code_Entity_Space"
        A --> E_CODE["PPDocLayoutV2LayoutModel"]
        B --> F_CODE["_CpuSinePositionEmbedding"]
        C --> G_CODE["_post_process_object_detection"]
        D --> H_CODE["_get_order_seqs"]
        E --> I_CODE["PPDocLayoutV2LayoutModelONNX"]
    end

    E_CODE -.-> E_FILE["mineru/model/layout/pp_doclayoutv2.py"]
    F_CODE -.-> F_FILE["mineru/model/layout/pp_doclayoutv2.py"]
    G_CODE -.-> G_FILE["mineru/model/layout/pp_doclayoutv2.py"]
    H_CODE -.-> H_FILE["mineru/model/layout/pp_doclayoutv2.py"]
    I_CODE -.-> I_FILE["mineru/model/layout/pp_doclayout_v2_onnx.py"]
```
Sources: [mineru/model/layout/pp_doclayoutv2.py:36-163](), [mineru/model/layout/pp_doclayout_v2_onnx.py:34-155]()

---

## 2. Model Registry & Backend Selection

The model registry manages remote repository mappings, download paths, and deployment tier requirements, while ONNX runtime managers handle execution sessions and thread configurations.

### ONNX Session Management
- **`ort_session()`**: Creates standard CPU inference sessions with configurable intra/inter-op threads [mineru/model/runtime/onnx.py:1-53]().
- **`table_ort_session()`**: Manages table-specific ONNX sessions with device selection, automatic CUDA execution provider binding with heuristic conv algorithms, and robust fallback to CPU on initialization failures [mineru/model/runtime/onnx.py:55-107]().
- **`configure_ort_threads()`**: Sets session thread counts, prioritizing explicit arguments, then environment variables (`MINERU_INTRA_OP_NUM_THREADS`, `MINERU_INTER_OP_NUM_THREADS`) [mineru/model/runtime/onnx.py:24-39]().

### Model Repositories
Defined in `mineru/model/registry.py`:
- `MINERU_4_MODELS_TORCH`: Maps layout, table, OCR, and MFR weights for the PyTorch backend [mineru/model/registry.py:15-31]().
- `MINERU_4_MODELS_ONNX`: Maps layout, table, OCR, and MFR ONNX inference models and configurations [mineru/model/registry.py:42-64]().
- `small_model_repo()` & `vlm_model_repo()`: Select repositories dynamically based on requested backend or engine [mineru/model/registry.py:101-113]().
- `model_repos_for_tier()`: Aggregates required model repositories based on deployment tier (`basic`, `standard`) and configuration settings [mineru/model/registry.py:133-154]().

### Model Registry and Runtime Code Entity Mapping

Title: "Model Registry and Runtime Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Small Model Repo Selector"]
        B["Table ONNX Session Factory"]
        C["ORT Thread Configuration"]
        D["Tier Resource Resolution"]
    end

    subgraph "Code_Entity_Space"
        A --> D_CODE["small_model_repo"]
        B --> E_CODE["table_ort_session"]
        C --> F_CODE["configure_ort_threads"]
        D --> G_CODE["model_repos_for_tier"]
    end

    D_CODE -.-> D_FILE["mineru/model/registry.py"]
    E_CODE -.-> E_FILE["mineru/model/runtime/onnx.py"]
    F_CODE -.-> F_FILE["mineru/model/runtime/onnx.py"]
    G_CODE -.-> G_FILE["mineru/model/registry.py"]
```
Sources: [mineru/model/registry.py:101-154](), [mineru/model/runtime/onnx.py:24-107]()

---

## 3. Device Detection & Memory Management

The runtime management package under `mineru/model/runtime/` handles hardware acceleration targets, memory cleanups, heap optimizations, and thread-safe singleton initialization [mineru/model/runtime/device.py:1-80](), [mineru/model/runtime/memory.py:1-123]().

### Memory & Heap Management
- **`clean_memory(device)`**: Dispatches framework-specific cache clearing (`torch.cuda.empty_cache`, `torch.mps.empty_cache`, etc.) and triggers Python garbage collection (`gc.collect`) [mineru/model/runtime/memory.py:59-85]().
- **`get_vram(device)`**: Probes total VRAM in integer gigabytes or honors the `MINERU_VIRTUAL_VRAM_SIZE` environment variable override [mineru/model/runtime/memory.py:87-121]().
- **`trim_process_heap()`**: Uses `ctypes` to bind to `malloc_trim` on Linux platforms when `MINERU_MALLOC_TRIM` is enabled, returning idle heap memory back to the operating system [mineru/model/runtime/memory.py:18-44]().

### Device Detection & Backend Resolution
- **`get_device()`**: Detects active hardware accelerators (CUDA, MPS, NPU, XPU, or fallback CPU) [mineru/model/runtime/device.py:15-50]().
- **`resolve_small_model_backend()`**: Selects between `onnx` and `torch` based on available modules and target hardware capabilities [mineru/model/runtime/device.py:64-77]().
- **`initialize_torch_threads()` & `effective_cpu_count()`**: Manages CPU thread limits and thread pool propagation for PyTorch operators under concurrency constraints [mineru/model/runtime/cpu_threads.py:16-68]().
- **`native_gpu_memory()` & `torch_gpu_memory()`**: Provides precise VRAM capacity and budget inspection using Windows DXGI adapters or Vulkan heaps without loading heavy framework runtimes prematurely [mineru/model/runtime/gpu_memory.py:39-140]().

Sources: [mineru/model/runtime/memory.py:1-123](), [mineru/model/runtime/device.py:1-80](), [mineru/model/runtime/cpu_threads.py:16-75](), [mineru/model/runtime/gpu_memory.py:39-140]()

---

# Page: Table Recognition

# Table Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mineru/model/registry.py](mineru/model/registry.py)
- [mineru/model/runtime/__init__.py](mineru/model/runtime/__init__.py)
- [mineru/model/runtime/hybrid.py](mineru/model/runtime/hybrid.py)
- [mineru/model/runtime/onnx.py](mineru/model/runtime/onnx.py)
- [mineru/model/table/cls/mineru_table_ori_cls.py](mineru/model/table/cls/mineru_table_ori_cls.py)
- [mineru/model/table/cls/paddle_table_cls.py](mineru/model/table/cls/paddle_table_cls.py)
- [mineru/model/table/rec/slanet_plus/__init__.py](mineru/model/table/rec/slanet_plus/__init__.py)
- [mineru/model/table/rec/slanet_plus/main.py](mineru/model/table/rec/slanet_plus/main.py)
- [mineru/model/table/rec/slanet_plus/matcher.py](mineru/model/table/rec/slanet_plus/matcher.py)
- [mineru/model/table/rec/slanet_plus/matcher_utils.py](mineru/model/table/rec/slanet_plus/matcher_utils.py)
- [mineru/model/table/rec/slanet_plus/table_structure.py](mineru/model/table/rec/slanet_plus/table_structure.py)
- [mineru/model/table/rec/slanet_plus/table_structure_utils.py](mineru/model/table/rec/slanet_plus/table_structure_utils.py)
- [mineru/model/table/rec/unet_table/__init__.py](mineru/model/table/rec/unet_table/__init__.py)
- [mineru/model/table/rec/unet_table/main.py](mineru/model/table/rec/unet_table/main.py)
- [mineru/model/table/rec/unet_table/table_recover.py](mineru/model/table/rec/unet_table/table_recover.py)
- [mineru/model/table/rec/unet_table/table_structure_unet.py](mineru/model/table/rec/unet_table/table_structure_unet.py)
- [mineru/model/table/rec/unet_table/utils.py](mineru/model/table/rec/unet_table/utils.py)
- [mineru/model/table/rec/unet_table/utils_table_line_rec.py](mineru/model/table/rec/unet_table/utils_table_line_rec.py)
- [mineru/model/table/rec/unet_table/utils_table_recover.py](mineru/model/table/rec/unet_table/utils_table_recover.py)
- [tests/fixtures/native_pdf_table_issue5669.json](tests/fixtures/native_pdf_table_issue5669.json)
- [tests/fixtures/native_pdf_table_text_quality.json](tests/fixtures/native_pdf_table_text_quality.json)
- [tests/unittest/test_directml_runtime.py](tests/unittest/test_directml_runtime.py)
- [tests/unittest/test_native_pdf_table_issue5669.py](tests/unittest/test_native_pdf_table_issue5669.py)
- [tests/unittest/test_native_pdf_table_text_quality.py](tests/unittest/test_native_pdf_table_text_quality.py)
- [tests/unittest/test_table_atomic_tokens.py](tests/unittest/test_table_atomic_tokens.py)
- [tests/unittest/test_table_onnx_runtime.py](tests/unittest/test_table_onnx_runtime.py)

</details>



The purpose of this page is to document the table recognition system in MinerU, a dual-path pipeline designed to handle both "Wired" (tables with explicit grid lines) and "Wireless" (tables relying on whitespace alignment) structures. It covers automated orientation correction, specialized classification, matcher utilities, and table recovery grid reconstruction.

---

## System Architecture & Processing Pipeline

When a table region is detected by the layout model, the system extracts the table image and routes it through a series of specialized models managed by registry and singleton patterns.

**Diagram: Table Recognition Pipeline Architecture**
```mermaid
graph TD
    subgraph "Preprocessing"
        A["BatchAnalyze"] --> B["MineruTableOrientationClsModel"]
        B --> C["PaddleTableClsModel"]
    end

    subgraph "ModelArbitration"
        C -- "WiredTable" --> D["WiredTableRecognition"]
        C -- "WirelessTable" --> E["PaddleTableModel"]
    end

    subgraph "WiredPath"
        D --> D1["TSRUnet"]
        D1 --> D2["TableRecover"]
        D2 --> D3["fill_blank_rec"]
    end

    subgraph "WirelessPath"
        E --> E1["TableStructurer"]
        E1 --> E2["TableMatch"]
    end

    subgraph "OutputGeneration"
        D3 --> F["plot_html_table"]
        E2 --> G["PaddleTable"]
        F --> H["FinalHTMLOutput"]
        G --> H
    end
```
Sources: [mineru/model/table/rec/unet_table/main.py:66-121](), [mineru/model/table/rec/slanet_plus/main.py:153-183](), [mineru/model/table/cls/paddle_table_cls.py:132-147]()

---

## Orientation & Classification

Before recognition begins, classification steps ensure the table image is in the optimal state for recognition models.

### 1. Orientation Correction
The orientation logic ensures tables are upright before structural analysis.
- **Model Class:** `MineruTableOrientationClsModel` defined in [mineru/model/table/cls/mineru_table_ori_cls.py:26-29]().
- **Logic:** Uses a dual-gated approach. First, rotation candidates are identified by detecting vertical high-aspect-ratio text boxes [mineru/model/table/cls/mineru_table_ori_cls.py:82-91](). If candidates are found, OCR recognition is performed across three rotations (0°, 90°, 270°) to select the optimal orientation score [mineru/model/table/cls/mineru_table_ori_cls.py:162-168]().
- **Parameters:** Samples up to `ORIENTATION_SCORE_MAX_SAMPLE_BOXES` (18 boxes) for scoring [mineru/model/table/cls/mineru_table_ori_cls.py:19-19]() and uses a priority threshold (`ORIENTATION_ZERO_SCORE_PRIORITY_THRESHOLD = 0.9`) for 0° orientation to avoid unnecessary rotations [mineru/model/table/cls/mineru_table_ori_cls.py:21-21]().

### 2. Wired vs. Wireless Classification
The `PaddleTableClsModel` class [mineru/model/table/cls/paddle_table_cls.py:12-25]() determines which recognition path to execute.
- **Wired Tables:** Characterized by visible cell borders. Handled by the UNet-based `TSRUnet` [mineru/model/table/rec/unet_table/table_structure_unet.py:25-35]().
- **Wireless Tables:** Characterized by open structures relying on whitespace alignment. Handled by `PaddleTable` and `TableStructurer` [mineru/model/table/rec/slanet_plus/main.py:37-41]().
- **Runtime:** Uses an ONNX inference session via `table_ort_session` [mineru/model/runtime/onnx.py:167-176]() to predict class probabilities and confidence scores [mineru/model/table/cls/paddle_table_cls.py:63-74]().
- **Preprocessing:** Images are resized and normalized using ImageNet mean/std parameters [mineru/model/table/cls/paddle_table_cls.py:27-61]().

Sources: [mineru/model/table/cls/mineru_table_ori_cls.py:26-185](), [mineru/model/table/cls/paddle_table_cls.py:12-74](), [mineru/model/runtime/onnx.py:167-176]()

---

## Wired Table Recognition (TSRUnet)

The wired path uses a UNet-based architecture to segment table lines and a geometric recovery algorithm to reconstruct the grid.

### TSRUnet Model
The `TSRUnet` class [mineru/model/table/rec/unet_table/table_structure_unet.py:25-35]() performs:
1. **Inference:** Predicts a segmentation mask where pixel values distinguish horizontal lines (1) and vertical lines (2) [mineru/model/table/rec/unet_table/table_structure_unet.py:36-80]().
2. **Line Extraction:** Uses morphological operations and `get_table_line` [mineru/model/table/rec/unet_table/utils_table_line_rec.py:126-139]() to extract discrete line segments [mineru/model/table/rec/unet_table/table_structure_unet.py:116-125]().
3. **Refinement:** Adjusts and extends lines to ensure intersections close properly via `final_adjust_lines` and `adjust_lines` [mineru/model/table/rec/unet_table/table_structure_unet.py:126-134]().
4. **Rotation Fix:** Calculates rotation angles via `cal_rotate_angle` [mineru/model/table/rec/unet_table/table_structure_unet.py:161-175]() and applies unrotation transformations to normalize the grid [mineru/model/table/rec/unet_table/table_structure_unet.py:136-147]().

### TableRecover & Grid Reconstruction
The `WiredTableRecognition` class [mineru/model/table/rec/unet_table/main.py:59-65]() orchestrates recovery:
- **`TableRecover`:** Transforms predicted polygons into a logical grid structure with `logic_points` [mineru/model/table/rec/unet_table/table_recover.py:1-50]().
- **Cell Matching:** Maps OCR detection boxes to predicted polygons using `match_ocr_cell` [mineru/model/table/rec/unet_table/main.py:101-101]().
- **Blank Filling:** If a detected cell has no OCR content, the system crops the region and performs targeted OCR via `fill_blank_rec` [mineru/model/table/rec/unet_table/main.py:170-187](). Noise filtering is applied via `_should_drop_blank_cell_rec_result` [mineru/model/table/rec/unet_table/main.py:158-169]().
- **HTML Plotting:** Generates the final HTML representation using `plot_html_table` [mineru/model/table/rec/unet_table/main.py:113-113]().

Sources: [mineru/model/table/rec/unet_table/main.py:44-187](), [mineru/model/table/rec/unet_table/table_structure_unet.py:25-175](), [mineru/model/table/rec/unet_table/utils_table_line_rec.py:126-139]()

---

## Wireless Table Recognition (SlanetPlus)

Wireless tables are processed using the `PaddleTableModel` wrapper around the `PaddleTable` and `TableStructurer` classes [mineru/model/table/rec/slanet_plus/main.py:37-159]().

### TableStructurer
The `TableStructurer` class [mineru/model/table/rec/slanet_plus/table_structure.py:27-36]() utilizes an ONNX model session (`OrtInferSession`) to predict both table structure HTML tokens (`structure_probs`) and cell bounding boxes (`loc_preds`) [mineru/model/table/rec/slanet_plus/table_structure.py:47-56](). It supports batch processing via `batch_process` [mineru/model/table/rec/slanet_plus/table_structure.py:66-109]().

### TableMatch & HTML Reconstruction
The `PaddleTable` class coordinates structural alignment [mineru/model/table/rec/slanet_plus/main.py:37-70]():
1. **Normalization & Scaling:** Adapts bounding boxes using `adapt_slanet_plus` [mineru/model/table/rec/slanet_plus/main.py:137-145]().
2. **Matcher Utility:** Pairs OCR results with predicted cells using `TableMatch` [mineru/model/table/rec/slanet_plus/matcher.py:1-50]().
3. **Logic Point Decoding:** Decodes logical span points from predicted structures via `decode_logic_points` [mineru/model/table/rec/slanet_plus/main.py:68-68]().

Sources: [mineru/model/table/rec/slanet_plus/main.py:37-145](), [mineru/model/table/rec/slanet_plus/table_structure.py:27-109](), [mineru/model/table/rec/slanet_plus/table_structure_utils.py:27-70]()

---

## Matcher Utilities & HTML Refinement

Post-processing utilities under `slanet_plus/matcher_utils.py` clean up HTML tokens generated during table matching:
- **`deal_bb`:** Ensures bold tags (`<b>`) are correctly placed inside table header cells (`<thead>`).
- **`deal_duplicate_bb`:** Removes duplicate bold wrappers within a single cell token.
- **`deal_isolate_span`:** Fixes malformed span tags caused by erroneous model predictions.

Sources: [mineru/model/table/rec/slanet_plus/table_structure_utils.py:103-166]()

---

## Code Entity Mapping & Summary

**Diagram: Code Entity Association Map**
```mermaid
classDiagram
    class WiredTableRecognition {
        +__call__(img, ocr_result, **kwargs)
        +fill_blank_rec(img, sorted_polygons, cell_box_map)
        +transform_res(cell_box_det_map, polygons, logi_points)
    }
    class PaddleTableModel {
        +predict(image, ocr_result)
        +batch_predict(table_res_list, batch_size)
    }
    class PaddleTableClsModel {
        +predict(input_img)
        +batch_predict(img_info_list, batch_size)
    }
    class MineruTableOrientationClsModel {
        +predict(input_img)
    }
    class TSRUnet {
        +__call__(img, **kwargs)
        +preprocess(img)
        +postprocess(img, pred, **kwargs)
    }
    class TableStructurer {
        +process(img)
        +batch_process(img_list)
    }
    class TableMatch {
        +__call__(pred_structures, cell_bboxes, dt_boxes, rec_res)
        +decode_logic_points(pred_structures)
    }

    WiredTableRecognition *-- TSRUnet : "uses"
    PaddleTableModel *-- TableStructurer : "uses"
    PaddleTableModel *-- TableMatch : "uses"
```
Sources: [mineru/model/table/rec/unet_table/main.py:59-65](), [mineru/model/table/rec/slanet_plus/main.py:153-159](), [mineru/model/table/cls/paddle_table_cls.py:12-25](), [mineru/model/table/cls/mineru_table_ori_cls.py:26-29](), [mineru/model/table/rec/unet_table/table_structure_unet.py:25-35](), [mineru/model/table/rec/slanet_plus/table_structure.py:27-36]()

| System Concept | Implementation Class | Primary File |
| :--- | :--- | :--- |
| **Wired Recognition** | `WiredTableRecognition` | [mineru/model/table/rec/unet_table/main.py:59-65]() |
| **Wireless Recognition** | `PaddleTableModel` | [mineru/model/table/rec/slanet_plus/main.py:153-159]() |
| **Wired Structure Model** | `TSRUnet` | [mineru/model/table/rec/unet_table/table_structure_unet.py:25-35]() |
| **Wireless Structure Model** | `TableStructurer` | [mineru/model/table/rec/slanet_plus/table_structure.py:27-36]() |
| **Table Classifier** | `PaddleTableClsModel` | [mineru/model/table/cls/paddle_table_cls.py:12-25]() |
| **Orientation Classifier** | `MineruTableOrientationClsModel` | [mineru/model/table/cls/mineru_table_ori_cls.py:26-29]() |
| **Table Matcher** | `TableMatch` | [mineru/model/table/rec/slanet_plus/table_structure.py:27-36]() |

Sources: [mineru/model/table/rec/unet_table/main.py:59-65](), [mineru/model/table/rec/slanet_plus/main.py:153-159](), [mineru/model/table/rec/unet_table/table_structure_unet.py:25-35](), [mineru/model/table/rec/slanet_plus/table_structure.py:27-36](), [mineru/model/table/cls/paddle_table_cls.py:12-25](), [mineru/model/table/cls/mineru_table_ori_cls.py:26-29]()

---

# Page: OCR Engine

# OCR Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mineru/model/_internal/pytorchocr/base_ocr_v20.py](mineru/model/_internal/pytorchocr/base_ocr_v20.py)
- [mineru/model/_internal/pytorchocr/infer/predict_det.py](mineru/model/_internal/pytorchocr/infer/predict_det.py)
- [mineru/model/_internal/pytorchocr/infer/predict_rec.py](mineru/model/_internal/pytorchocr/infer/predict_rec.py)
- [mineru/model/_internal/pytorchocr/infer/pytorchocr_utility.py](mineru/model/_internal/pytorchocr/infer/pytorchocr_utility.py)
- [mineru/model/_internal/pytorchocr/modeling/backbones/rec_lcnetv4.py](mineru/model/_internal/pytorchocr/modeling/backbones/rec_lcnetv4.py)
- [mineru/model/_internal/pytorchocr/utils/resources/arch_config.yaml](mineru/model/_internal/pytorchocr/utils/resources/arch_config.yaml)
- [mineru/model/_internal/pytorchocr/utils/resources/models_config.yml](mineru/model/_internal/pytorchocr/utils/resources/models_config.yml)
- [mineru/model/ocr/db_postprocess.py](mineru/model/ocr/db_postprocess.py)
- [mineru/model/ocr/image.py](mineru/model/ocr/image.py)
- [mineru/model/ocr/pp_ocr_v6_onnx.py](mineru/model/ocr/pp_ocr_v6_onnx.py)
- [mineru/model/ocr/pytorch_paddle.py](mineru/model/ocr/pytorch_paddle.py)
- [mineru/model/ocr/results.py](mineru/model/ocr/results.py)
- [mineru/model/ocr/seal_crop.py](mineru/model/ocr/seal_crop.py)
- [mineru/model/ocr/seal_det_warp.py](mineru/model/ocr/seal_det_warp.py)
- [tests/fixtures/model_image_reference.json](tests/fixtures/model_image_reference.json)
- [tests/fixtures/seal_crop_degenerate.json](tests/fixtures/seal_crop_degenerate.json)
- [tests/unittest/test_ocr_detector_precision.py](tests/unittest/test_ocr_detector_precision.py)
- [tests/unittest/test_ocr_text_crop_degenerate.py](tests/unittest/test_ocr_text_crop_degenerate.py)
- [tests/unittest/test_seal_crop_degenerate.py](tests/unittest/test_seal_crop_degenerate.py)

</details>



## Purpose and Scope

The OCR Engine in MinerU is a high-performance, multi-language optical character recognition subsystem built upon a custom port of PaddleOCR to PyTorch (`mineru/model/_internal/pytorchocr`), alongside a high-throughput ONNX runtime backend (`mineru/model/ocr/pytorch_paddle.py`, `mineru/model/ocr/pp_ocr_v6_onnx.py`) [mineru/model/ocr/pytorch_paddle.py:15-16](), [mineru/model/ocr/pp_ocr_v6_onnx.py:2-13](). It enables seamless integration with PyTorch and ONNX execution pipelines while leveraging pre-trained weights from the PaddleOCR ecosystem to handle multilingual text recognition, document layout integration, and specialized seal/stamp extraction.

Sources: [mineru/model/ocr/pytorch_paddle.py:15-16](), [mineru/model/ocr/pp_ocr_v6_onnx.py:2-13]()

---

## PaddleOCR-to-PyTorch Port & `PytorchPaddleOCR`

The primary PyTorch-backed interface for OCR operations is the `PytorchPaddleOCR` class, which inherits from `TextSystem` [mineru/model/ocr/pytorch_paddle.py:45-50](). It orchestrates detection and recognition models, manages language-specific configurations, and coordinates execution precision and batch processing.

### Implementation and Data Flow

1.  **Initialization**: The engine initializes hardware devices via `resolve_model_device()` [mineru/model/ocr/pytorch_paddle.py:56]() and normalizes requested languages against supported keys defined in `models_config.yml` [mineru/model/ocr/pytorch_paddle.py:57-64]().
2.  **Model Resolution**: Model weights are retrieved via the model registry (`MINERU_4_MODELS_TORCH.pytorch_paddle`) [mineru/model/ocr/pytorch_paddle.py:66-67](), using architectures configured in `models_config.yml` [mineru/model/ocr/pytorch_paddle.py:57-59]().
3.  **Precision Management**: The base network classes control execution precision, enforcing `fp32` on CPU or specialized detector layers while supporting `fp16` on accelerators for recognition components [mineru/model/_internal/pytorchocr/infer/predict_det.py:129-133](), [tests/unittest/test_ocr_detector_precision.py:62-88]().

### OCR Engine Code Entity Mapping Diagram
This diagram bridges the natural language space to code entities within the PyTorch OCR port.

Title: "OCR Engine Code Entity Space"
```mermaid
graph TD
    subgraph "InterfaceLayer"
        PytorchPaddleOCR["PytorchPaddleOCR[mineru/model/ocr/pytorch_paddle.py]"]
    end

    subgraph "RuntimeAndBase"
        BaseOCRV20["BaseOCRV20[mineru/model/_internal/pytorchocr/base_ocr_v20.py]"] --> BaseModel["BaseModel[mineru/model/_internal/pytorchocr/modeling/backbones/rec_lcnetv4.py]"]
        PytorchPaddleOCR --> TextSystem["TextSystem[mineru/model/_internal/pytorchocr/infer/predict_system.py]"]
        TextSystem --> BaseOCRV20
    end

    subgraph "InferenceModules"
        TextDetector["TextDetector[mineru/model/_internal/pytorchocr/infer/predict_det.py]"] --> DBPostProcess["DBPostProcess[mineru/model/ocr/db_postprocess.py]"]
        TextRecognizer["TextRecognizer[mineru/model/_internal/pytorchocr/infer/predict_rec.py]"] --> CTCDecode["CTCLabelDecode"]
    end

    TextSystem --> TextDetector
    TextSystem --> TextRecognizer
```
Sources: [mineru/model/ocr/pytorch_paddle.py:45-92](), [mineru/model/_internal/pytorchocr/base_ocr_v20.py:10-119](), [mineru/model/_internal/pytorchocr/infer/predict_det.py:15-122](), [mineru/model/_internal/pytorchocr/infer/predict_system.py:15-103]()

---

## PP-OCR v6 ONNX Backend

To support fast CPU execution and alternative runtimes, MinerU provides an ONNX-backed implementation of PP-OCRv6 configured through the model registry [mineru/model/ocr/pp_ocr_v6_onnx.py:2-13]().

*   **TextDetectorONNX**: Implements DB-based text detection using ONNX Runtime sessions (`ort_session`). It applies resize and normalization operators before running inference and executing `DBPostProcess` [mineru/model/ocr/pp_ocr_v6_onnx.py:63-116]().
*   **TextRecognizerONNX**: Performs text recognition using ONNX Runtime without requiring a full PyTorch runtime stack [mineru/model/ocr/pp_ocr_v6_onnx.py:37]().
*   **Character Dictionaries**: Character mappings are loaded via `_load_character_dict()`, supporting both plain-text line-delimited files and YAML configuration formats [mineru/model/ocr/pp_ocr_v6_onnx.py:45-58]().

Sources: [mineru/model/ocr/pp_ocr_v6_onnx.py:2-116]()

---

## Detection and Recognition Batching & Precision

The OCR engine optimizes throughput and numeric stability through batched operations and precision policies:

*   **Detection Preprocessing & Precision**: `TextDetector` normalizes input shapes using `_preprocess_det_image()` to generate contiguous float arrays and scale tensors [mineru/model/_internal/pytorchocr/infer/predict_det.py:138-150](). On Apple Silicon (`mps`), standard text detection defaults to CPU execution (`use_cpu_det`) to reduce cold-start latency unless specialized seal modes are active [mineru/model/_internal/pytorchocr/infer/predict_det.py:15-24](). Furthermore, because detector BatchNorm running statistics exceed `fp16` numeric ranges, detector models strictly force `fp32` execution across all accelerators (`precision_override="fp32"`) [mineru/model/_internal/pytorchocr/infer/predict_det.py:129-133](), [tests/unittest/test_ocr_detector_precision.py:62-88]().
*   **Recognition Batching**: `PytorchPaddleOCR` configures a default recognition batch size (`rec_batch_num = 6`) to process multiple cropped text lines concurrently [mineru/model/ocr/pytorch_paddle.py:70-71]().

Sources: [mineru/model/_internal/pytorchocr/infer/predict_det.py:15-150](), [mineru/model/ocr/pytorch_paddle.py:70-71](), [tests/unittest/test_ocr_detector_precision.py:62-88]()

---

## Seal Detection, Warping, Cropping & Debugging

When handling seals or stamps (`requested_lang in ['seal', 'seal_lite']`), the engine switches to specialized parameters and geometric transformation pipelines [mineru/model/ocr/pytorch_paddle.py:53]().

*   **Specialized Parameters**: Sets specialized limits (`det_limit_side_len = 736`), tighter box thresholds (`det_db_box_thresh = 0.6`), unclip ratios (`det_db_unclip_ratio = 0.5`), and polygon box types (`det_box_type = 'poly'`) [mineru/model/ocr/pytorch_paddle.py:72-83]().
*   **Polygon Sorting and Cropping**: `SortPolyBoxes` ranks polygon bounding boxes by their vertical coordinates, while `CropByPolys` extracts rotated or perspective-warped crops, filtering out zero-size degenerate shapes prior to calling `perspective_matrix()` or `warp_image()` [mineru/model/ocr/pytorch_paddle.py:94-95](), [mineru/model/ocr/seal_crop.py:26-122]().
*   **Debug Artifacts**: Controlled by `_resolve_seal_debug_dir()`, when `MINERU_SEAL_OCR_DEBUG` or `MINERU_SEAL_OCR_DEBUG_DIR` is set, `_dump_seal_debug_artifacts()` dumps input images, detection visualisations, individual crops, and `meta.json` records into debug directories [mineru/model/ocr/pytorch_paddle.py:97-159]().

### Seal OCR Code Entity Space & Processing Flow
This diagram bridges the seal OCR and geometry classes to code execution pathways.

Title: "Seal OCR Warping and Cropping Flow"
```mermaid
graph TD
    subgraph "SealConfiguration"
        Check["PytorchPaddleOCR.__init__[mineru/model/ocr/pytorch_paddle.py]"] --> Config["Apply Seal Hyperparameters"]
        Config --> Det["TextDetector[mineru/model/_internal/pytorchocr/infer/predict_det.py]"]
    end

    subgraph "GeometryAndWarping"
        Det --> Sort["SortPolyBoxes[mineru/model/ocr/seal_crop.py]"]
        Sort --> Crop["CropByPolys[mineru/model/ocr/seal_crop.py]"]
        Crop --> Warp["Homography[mineru/model/ocr/seal_det_warp.py]"]
        Warp --> Rectifier["CurveTextRectifier[mineru/model/ocr/seal_det_warp.py]"]
    end

    subgraph "DebuggingAndRecognition"
        Warp --> Debug["_dump_seal_debug_artifacts[mineru/model/ocr/pytorch_paddle.py]"]
        Warp --> Rec["TextRecognizer[mineru/model/_internal/pytorchocr/infer/predict_rec.py]"]
    end
```
Sources: [mineru/model/ocr/pytorch_paddle.py:53-159](), [mineru/model/_internal/pytorchocr/infer/predict_det.py:15-122](), [mineru/model/ocr/seal_crop.py:26-122](), [mineru/model/ocr/seal_det_warp.py:32-145]()

---

## OCR Result Structures, Filtering & Coordinate Mapping

The OCR subsystem maps raw spatial predictions back into page-level analyze blocks via `mineru/model/ocr/results.py` and `mineru/model/ocr/image.py`.

*   **Confidence & Size Thresholds**: `OcrConfidence` defines minimum thresholds (`min_confidence = 0.5`, `min_width = 3`) to filter out low-scoring or degenerate narrow fragments produced during formula mask slicing [mineru/model/ocr/results.py:15-20]().
*   **Result List Generation**: `get_ocr_result_list()` processes raw detection boxes, filters zero-width/low-score regions, handles angle corrections via `calculate_is_angle()`, and maps coordinates back by accounting for padding/cropping offsets (`useful_list`) [mineru/model/ocr/results.py:41-98]().
*   **Degenerate Crop Protection**: `get_rotate_crop_image()` checks polygon dimensions before invoking perspective transforms, discarding zero-width or zero-height crops to prevent interpolation exceptions [mineru/model/ocr/image.py:85-111]().

Sources: [mineru/model/ocr/results.py:15-98](), [mineru/model/ocr/image.py:85-111]()

---

# Page: Formula Recognition (MFD/MFR)

# Formula Recognition (MFD/MFR)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mineru/doclib/rows.py](mineru/doclib/rows.py)
- [mineru/model/mfr/pp_formulanet/predict_formula.py](mineru/model/mfr/pp_formulanet/predict_formula.py)
- [mineru/model/mfr/pp_formulanet_plus_m_onnx.py](mineru/model/mfr/pp_formulanet_plus_m_onnx.py)
- [mineru/model/mfr/utils.py](mineru/model/mfr/utils.py)
- [mineru/model/runtime/memory.py](mineru/model/runtime/memory.py)
- [mineru/model/runtime/onnx_calibration.py](mineru/model/runtime/onnx_calibration.py)
- [mineru/model/vlm/selector.py](mineru/model/vlm/selector.py)
- [scripts/benchmark_onnx_selection.py](scripts/benchmark_onnx_selection.py)
- [scripts/check_transformers5_dependencies.py](scripts/check_transformers5_dependencies.py)
- [tests/unittest/test_dependency_compatibility_check.py](tests/unittest/test_dependency_compatibility_check.py)
- [tests/unittest/test_mfr_latex_utils.py](tests/unittest/test_mfr_latex_utils.py)
- [tests/unittest/test_model_backend_selection.py](tests/unittest/test_model_backend_selection.py)
- [tests/unittest/test_onnx_calibration.py](tests/unittest/test_onnx_calibration.py)
- [tests/unittest/test_opencv_boundaries.py](tests/unittest/test_opencv_boundaries.py)

</details>



The Formula Recognition subsystem in MinerU identifies mathematical expressions within document images and converts them into high-quality LaTeX strings. This process is split into two distinct stages: **Mathematical Formula Detection (MFD)**, which locates formulas on a page, and **Mathematical Formula Recognition (MFR)**, which performs the image-to-LaTeX conversion using either UniMERNet (via its HuggingFace-compatible port) or PP-FormulaNet models (including ONNX runtime execution paths).

Sources: [mineru/model/registry.py:15-64](), [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:35-79]()

---

## MFD/MFR Inference Pipeline

The pipeline operates by first detecting bounding boxes for formulas through layout analysis and then cropping those regions for sequence generation.

### 1. Mathematical Formula Detection (MFD)
MinerU utilizes specialized models for formula detection, integrated through the layout detection stage using **PP-DocLayoutV2**.

*   **Detection Categories**: The system distinguishes between `inline_formula` (formulas within text lines) and `display_formula` (standalone block formulas) [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:117-121]().
*   **Filtering Marginal Formulas**: Formulas detected within page marginals (headers/footers) are filtered out based on coverage thresholds to prevent misclassification of page furniture as formulas.
*   **Data Extraction**: The `_build_formula_items` method in `PPFormulaNetPlusMONNX` filters MFD results to extract items with formula labels and prepares them for batch recognition [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:107-131]().

Sources: [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:107-131]()

### 2. Mathematical Formula Recognition (MFR)
Once formula regions are identified, MFR models perform image-to-text conversion specifically tuned for mathematical notation. MinerU supports **UniMERNet** and **PP-FormulaNet** (available in PyTorch and ONNX via `mineru/model/registry.py`) [mineru/model/registry.py:15-64]().

#### Architecture Comparison

| Feature | UniMERNet (PyTorch/HF) | PP-FormulaNet (PyTorch/ONNX) |
| :--- | :--- | :--- |
| **Base Architecture** | Swin Transformer (Encoder) + MBart (Decoder) | PPHGNetV2 Backbone + Custom Head [mineru/model/_internal/pytorchocr/utils/resources/pp_formulanet_arch_config.yaml:8-11]() |
| **Implementation** | `UnimernetModel` / PyTorch Port | `PPFormulaNetPlusMONNX` [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:35]() |
| **Pre-processing** | `UniMERNetImgDecode` [mineru/model/mfr/pp_formulanet/processors.py:17]() | `UniMERNetImgDecode`, `UniMERNetTestTransform` [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:68-71]() |
| **Batching Strategy** | Area-based sorting [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:172-173]() | Area-based sorting with CPU batching (`CPU_BATCH_SIZE`) [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:30-173]() |
| **Decoder Head** | `UniMERNetHead` [mineru/model/_internal/pytorchocr/modeling/heads/rec_unimernet_head.py:38]() | `PPFormulaNet_Head` [mineru/model/_internal/pytorchocr/utils/resources/pp_formulanet_arch_config.yaml:11]() |

Sources: [mineru/model/registry.py:15-64](), [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:30-79](), [mineru/model/mfr/pp_formulanet/processors.py:17-50](), [mineru/model/_internal/pytorchocr/utils/resources/pp_formulanet_arch_config.yaml:1-25]()

### Data Flow: From Detection to LaTeX

#### Diagram: "FormulaRecognitionDataFlow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DocumentImage["DocumentImage"] --> LayoutMFDResultsBoxes["LayoutMFDResultsBoxes"]
        LaTeXStrings["LaTeXStrings"] --> FinalMarkdownOrMiddleJson["FinalMarkdownOrMiddleJson"]
    end

    subgraph "CodeEntitySpace"
        LayoutMFDResultsBoxes --> PPFormulaNetPlusMONNX_build_formula_items["PPFormulaNetPlusMONNX._build_formula_items"]
        PPFormulaNetPlusMONNX_build_formula_items --> PPFormulaNetPlusMONNX_infer_batch["PPFormulaNetPlusMONNX._infer_batch"]
        PPFormulaNetPlusMONNX_infer_batch --> PPFormulaNetPlusMONNX["PPFormulaNetPlusMONNX"]
        PPFormulaNetPlusMONNX --> fix_latex_left_right["fix_latex_left_right"]
        fix_latex_left_right --> fix_latex_environments["fix_latex_environments"]
        fix_latex_environments --> LaTeXStrings
    end
```
Sources: [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:107-185](), [mineru/model/mfr/utils.py:10-50](), [mineru/model/mfr/utils.py:173-197]()

---

## ONNX Export and Validation Scripts

MinerU provides dedicated model structures and configuration files in the model registry (`MINERU_4_MODELS_ONNX`) to convert PyTorch MFR checkpoints into ONNX graphs and verify numerical equivalence [mineru/model/registry.py:42-64]().

*   **Model Weights and Configs**: `pp_formulanet_plus_m_weights` and `pp_formulanet_plus_m_config` define paths for both Torch and ONNX runtimes [mineru/model/registry.py:24-25](), [mineru/model/registry.py:58-59]().
*   **ONNX Session Creation**: `PPFormulaNetPlusMONNX` initializes inference sessions via `create_ort_session` and `ort_session` from `mineru.model.runtime.onnx` [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:55]().

Sources: [mineru/model/registry.py:15-64](), [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:35-79]()

---

## Transformers 5 Migration & Model Runtime

MinerU's internal PyTorch OCR and MFR stacks rely on adapted transformer structures (`UnimernetModel`, `MBartConfig`, and custom attention mask converters) to maintain compatibility with modern dependency constraints [mineru/model/_internal/pytorchocr/modeling/heads/rec_unimernet_head.py:151-193](), [mineru/model/_internal/pytorchocr/modeling/heads/rec_ppformulanet_head.py:43-116]().

*   **Cache Management**: Self-attention and cross-attention utilize growing layer caches (`GrowingLayerCache`) and specialized sequence generation handlers [mineru/model/_internal/pytorchocr/modeling/heads/generation_cache.py:1](), [mineru/model/_internal/pytorchocr/modeling/heads/rec_unimernet_head.py:17]().
*   **Backbone Builders**: `build_backbone` dispatches architecture configurations such as `PPHGNetV2_B6_Formula` and `PPHGNetV2_B4_Formula` for formula recognition tasks [mineru/model/_internal/pytorchocr/modeling/backbones/__init__.py:18-62]().

Sources: [mineru/model/_internal/pytorchocr/modeling/heads/rec_unimernet_head.py:17-193](), [mineru/model/_internal/pytorchocr/modeling/heads/rec_ppformulanet_head.py:43-116](), [mineru/model/_internal/pytorchocr/modeling/backbones/__init__.py:18-62]()

---

## LaTeX Post-Processing Utilities

Raw model outputs undergo rigorous post-processing in `mineru/model/mfr/utils.py` to fix formatting, font arguments, and delimiter issues [mineru/model/mfr/utils.py:10-205]().

*   **`fix_latex_left_right`**: Balances `\left` and `\right` delimiters and ensures they are followed by valid separators [mineru/model/mfr/utils.py:10-50]().
*   **`fix_left_right_pairs`**: Detects and fixes cases where `\left` and `\right` commands are not in the same grouping depth using brace stack tracking [mineru/model/mfr/utils.py:52-132]().
*   **`fix_latex_environments`**: Checks and repairs LaTeX environments like `array`, `matrix`, and `aligned` to ensure matching `\begin` and `\end` statements [mineru/model/mfr/utils.py:173-197]().
*   **`fix_mathring_font_arguments`**: Shared repair function ensuring unbracketed `\mathrm` arguments under `\mathring` are properly braced and idempotent [mineru/model/mfr/utils.py:199-205](), [tests/unittest/test_mfr_latex_utils.py:23-28]().

Sources: [mineru/model/mfr/utils.py:10-205](), [tests/unittest/test_mfr_latex_utils.py:23-28]()

---

## Technical Data Flow & Class Interaction

#### Diagram: "MFDMFRClassInteraction"
```mermaid
classDiagram
    class PPFormulaNetPlusMONNX {
        +__init__(model_path, config_path, device, intra_op_num_threads)
        +_build_formula_items(mfd_res, image, interline_enable)
        +_preprocess(img)
        +_decode_tokens(token_ids)
        +_infer_batch(crops, batch_size)
    }
    class UniMERNetDecode {
        +token2str(processor, token_ids)
    }
    class UniMERNetImgDecode {
        +img_decode(img)
        +resize(img, size)
    }
    class LatexUtils {
        +fix_latex_left_right(s, fix_delimiter)
        +fix_latex_environments(s)
        +fix_mathring_font_arguments(s)
    }

    PPFormulaNetPlusMONNX --> UniMERNetDecode : "uses decoder"
    PPFormulaNetPlusMONNX --> UniMERNetImgDecode : "uses image decoder"
    PPFormulaNetPlusMONNX ..> LatexUtils : "cleans LaTeX output"
```
Sources: [mineru/model/mfr/pp_formulanet_plus_m_onnx.py:35-79](), [mineru/model/mfr/pp_formulanet/processors.py:17-159](), [mineru/model/mfr/utils.py:10-205]()

---

# Page: VLM Models & Servers

# VLM Models & Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/model-assets.md](docs/next/model-assets.md)
- [mineru/backend/analysis/pdf/inline_recognition.py](mineru/backend/analysis/pdf/inline_recognition.py)
- [mineru/backend/analysis/pdf/ocr.py](mineru/backend/analysis/pdf/ocr.py)
- [mineru/backend/analysis/pdf/text/models.py](mineru/backend/analysis/pdf/text/models.py)
- [mineru/kit/vlm_server/llama_cpp_server.py](mineru/kit/vlm_server/llama_cpp_server.py)
- [mineru/model/runtime/llama_device.py](mineru/model/runtime/llama_device.py)
- [mineru/model/runtime/llama_probe.py](mineru/model/runtime/llama_probe.py)
- [mineru/model/runtime/vulkan.py](mineru/model/runtime/vulkan.py)
- [mineru/model/vlm/__init__.py](mineru/model/vlm/__init__.py)
- [mineru/model/vlm/async_runtime.py](mineru/model/vlm/async_runtime.py)
- [mineru/model/vlm/contracts.py](mineru/model/vlm/contracts.py)
- [mineru/model/vlm/engine_utils.py](mineru/model/vlm/engine_utils.py)
- [mineru/model/vlm/handles.py](mineru/model/vlm/handles.py)
- [mineru/model/vlm/runtime.py](mineru/model/vlm/runtime.py)
- [mineru/model/vlm/text_recognition.py](mineru/model/vlm/text_recognition.py)
- [scripts/validate_onnx_models.py](scripts/validate_onnx_models.py)
- [tests/unittest/test_llama_cpp_server.py](tests/unittest/test_llama_cpp_server.py)
- [tests/unittest/test_llama_device_policy.py](tests/unittest/test_llama_device_policy.py)
- [tests/unittest/test_llama_server_device_policy.py](tests/unittest/test_llama_server_device_policy.py)
- [tests/unittest/test_parser_model_preload.py](tests/unittest/test_parser_model_preload.py)
- [tests/unittest/test_pdf_memory_lifecycle.py](tests/unittest/test_pdf_memory_lifecycle.py)
- [tests/unittest/test_pdf_mfr_table_routing.py](tests/unittest/test_pdf_mfr_table_routing.py)
- [tests/unittest/test_vlm_remote.py](tests/unittest/test_vlm_remote.py)
- [tests/unittest/test_webgpu_architecture.py](tests/unittest/test_webgpu_architecture.py)

</details>



This page documents the Vision-Language Model (VLM) subsystem within MinerU, encompassing the runtime management (`mineru/model/vlm/runtime.py`), model selectors, engine utilities (`mineru/model/vlm/engine_utils.py`), client layers, and the standalone VLM server implementations located in `mineru/kit/vlm_server` (supporting llama.cpp, vLLM, LMDeploy, and MLX via the `mineru-kit vlm-server` command) [mineru/model/vlm/runtime.py:1-500](), [mineru/kit/vlm_server/llama_cpp_server.py:1-184]().

---

## 1. VLM Runtime & `ModelSingleton`

MinerU centralizes VLM lifecycle management through the `ModelSingleton` class to prevent redundant model instantiation and manage high VRAM consumption across parsing tasks [mineru/model/vlm/runtime.py:47-60]().

### Cache Key & Fingerprinting
The `ModelSingleton.get_model()` method constructs a deterministic cache key based on the requested backend, model path, server URL, and an options fingerprint [mineru/model/vlm/runtime.py:61-98](). Options are serialized and hashed using SHA-256 to ensure that distinct configuration overrides (such as concurrency or timeout limits) isolate distinct predictor instances [mineru/model/vlm/runtime.py:83-90]().

### Native Asynchronous Runtime Wrapper
Backends supporting asynchronous execution (`http-client` and `vllm-async-engine`) are wrapped in `AsyncVlmPredictor`, which offloads inference to a dedicated background event loop thread while exposing thread-safe synchronous and asynchronous entrypoints [mineru/model/vlm/runtime.py:80-98](), [mineru/model/vlm/runtime.py:172-176]().

Title: "ModelSingleton Initialization and Caching Flow"
```mermaid
graph TD
    A["ModelSingleton.get_model()"] --> B{"backend in async group?"}
    B -- "Yes" --> C["Wrap in AsyncVlmPredictor"]
    B -- "No" --> D["Directly Invoke Factory"]
    C --> E["Check ModelSingleton._models Cache"]
    D --> E
    E --> F{"Cache Key Exists?"}
    F -- "Yes" --> G["Return Cached Predictor Instance"]
    F -- "No" --> H["_create_model() Factory Execution"]
    H --> I["Initialize Engine / Client"]
    I --> J["Store in ModelSingleton._models"]
    J --> G
```
Sources: [mineru/model/vlm/runtime.py:37-118]()

Title: "Natural Language Space to Code Entity Space: VLM Runtime Mapping"
```mermaid
graph TD
    NaturalLanguage[""VLM Singleton Cache & Async Wrapper""] --> CodeSpace[""ModelSingleton and AsyncVlmPredictor""]
    CodeSpace --> MethodGetModel[""ModelSingleton.get_model()""]
    CodeSpace --> MethodCreateModel[""ModelSingleton._create_model()""]
    CodeSpace --> ClassAsyncPredictor[""AsyncVlmPredictor""]
    MethodGetModel --> MethodCreateModel
    MethodCreateModel --> ClassAsyncPredictor
```
Sources: [mineru/model/vlm/runtime.py:47-176]()

Sources: [mineru/model/vlm/runtime.py:47-176]()

---

## 2. Engine Utilities & Hardware Adaptation

The `mineru/model/vlm/engine_utils.py` module supplies helper utilities for hardware-specific configuration, device detection, and memory budgeting [mineru/model/vlm/engine_utils.py:1-186]().

- **Custom Logits Processors**: `enable_custom_logits_processors()` evaluates CUDA compute capability and vLLM version (requiring vLLM >= 0.10.1 and compute capability >= 8.0, with exemptions for newer vLLM versions) to decide whether to inject constrained decoding logits processors [mineru/model/vlm/engine_utils.py:14-68]().
- **LMDeploy Backend Selection**: `set_lmdeploy_backend()` automatically selects between `turbomind` and `pytorch` inference backends depending on the operating system and hardware accelerator (`ascend`, `maca`, `camb`, or `cuda`) [mineru/model/vlm/engine_utils.py:70-91]().
- **VRAM-Aware Sizing**: `set_default_gpu_memory_utilization()` and `set_default_batch_size()` query available VRAM via `get_vram()` to establish memory utilization fractions and default inference batch sizes (e.g., batch size 8 for >=16GB VRAM, 4 for >=8GB, and 1 for lower VRAM setups) [mineru/model/vlm/engine_utils.py:94-130]().

Title: "Hardware Adaptation and Engine Tuning Dataflow"
```mermaid
graph TD
    A["Engine Initialization"] --> B["get_device() & get_vram()"]
    B --> C["set_default_gpu_memory_utilization()"]
    B --> D["set_default_batch_size()"]
    B --> E["enable_custom_logits_processors()"]
    C --> F["Configure vLLM / LMDeploy Memory Ratio"]
    D --> G["Set Inference Batch Sizing"]
    E --> H["Enable/Disable Logits Constraints"]
    F & G & H --> I["Ready Engine Execution"]
```
Sources: [mineru/model/vlm/engine_utils.py:9-130]()

Sources: [mineru/model/vlm/engine_utils.py:1-186]()

---

## 3. VLM Client & Remote Protocol

When operating in remote client mode (`backend: http-client`), MinerU routes VLM inference requests through an OpenAI-compatible HTTP client wrapper [tests/unittest/test_vlm_remote.py:120-149]().

The client communicates with endpoints conforming to OpenAI Chat Completions specifications:
- `GET /v1/models`: Discovers available deployed models [tests/unittest/test_vlm_remote.py:75-84]().
- `POST /v1/chat/completions`: Submits multimodal image payloads and text prompts for structural extraction [tests/unittest/test_vlm_remote.py:85-101]().

Authentication is handled via Bearer tokens (`Authorization: Bearer <api-key>`), which are managed independently from document parsing server keys [tests/unittest/test_vlm_remote.py:68-74]().

Title: "VLM Remote Client Protocol Mapping"
```mermaid
graph TD
    A["MinerU Parse Task"] --> B["get_vlm_predictor(VlmConfig)"]
    B --> C["http-client backend"]
    C --> D["GET /proxy/v1/models"]
    C --> E["POST /proxy/v1/chat/completions"]
    D --> F["OpenAI-Compatible VLM Server"]
    E --> F
```
Sources: [tests/unittest/test_vlm_remote.py:40-149]()

Sources: [tests/unittest/test_vlm_remote.py:40-149]()

---

## 4. Standalone VLM Servers (`mineru-kit vlm-server`)

MinerU provides standalone VLM server binaries managed through the `mineru-kit vlm-server` CLI tool [mineru/kit/vlm_server/llama_cpp_server.py:1-10]().

### Supported Server Backends
| Engine Flag | Implementation Source | Target Environment |
| :--- | :--- | :--- |
| `vllm` | `mineru/kit/vlm_server/vllm_server.py` | Linux / NVIDIA / NPU |
| `lmdeploy` | `mineru/kit/vlm_server/lmdeploy_server.py` | Linux / Windows (Turbomind & PyTorch) |
| `mlx` | `mineru/kit/vlm_server/mlx_vlm_server.py` | Apple Silicon (macOS) |
| `llama.cpp` | `mineru/kit/vlm_server/llama_cpp_server.py` | Cross-platform GGUF execution [mineru/kit/vlm_server/llama_cpp_server.py:75-82]() |

The llama.cpp server implementation (`mineru/kit/vlm_server/llama_cpp_server.py`) inspects GGUF metadata via `_read_gguf_context_length()` to dynamically size the `--ctx-size` parameter based on training context length multiplied by the parallel slot count (`n_parallel`) [mineru/kit/vlm_server/llama_cpp_server.py:168-174](). It defaults to port `30000`, `99` GPU layers, and `4` parallel execution slots [mineru/kit/vlm_server/llama_cpp_server.py:23-25](). The `_read_gguf_context_length` function is robust to key order in GGUF files, ensuring it can correctly extract the context length even if `context_length` appears before `general.architecture` [mineru/kit/vlm_server/llama_cpp_server.py:175-184](), and returns 0 if no matching architecture is found [tests/unittest/test_llama_cpp_server.py:79-87]().

The `llama_cpp_server` also applies device policies determined by `resolve_llama_device()` [mineru/kit/vlm_server/llama_cpp_server.py:21-22](). This policy considers explicit user arguments (`-ngl`, `--n-gpu-layers`, `--device`) and environment variables (`LLAMA_ARG_N_GPU_LAYERS`, `LLAMA_ARG_DEVICE`) first [tests/unittest/test_llama_server_device_policy.py:41-58](). In automatic mode, it reuses the CPU/GPU decision from the small model backend (ONNX or Torch) [mineru/model/runtime/llama_device.py:75-80](). For Linux with Intel integrated GPUs using WebGPU, it automatically sets `GGML_VK_SERIALIZE_SUBMISSIONS=1` to work around known issues, unless the environment variable is already set [mineru/model/runtime/llama_device.py:88-97](), [docs/next/model-assets.md:40-45](). The server also handles `--offline` flags, which prevent model downloads for ONNX calibration [tests/unittest/test_llama_server_device_policy.py:69-73](), [docs/next/model-assets.md:49-50]().

Title: "Standalone VLM Server Command Dispatch"
```mermaid
graph TD
    A["mineru-kit vlm-server CLI"] -->|--engine argument| B{"Engine Selection"}
    B -- "mlx" --> C["mlx_vlm_server.main()"]
    B -- "vllm" --> D["vllm_server.main()"]
    B -- "lmdeploy" --> E["lmdeploy_server.main()"]
    B -- "auto / llama" --> F["llama_cpp_server.main()"]
    C -->|prepare_mlx_model_path| G["mlx_vlm.server"]
    F -->|llama_server_binary()| H["llama-server subprocess"]
```
Sources: [mineru/kit/vlm_server/llama_cpp_server.py:75-184](), [tests/unittest/test_llama_cpp_server.py:66-87]()

Title: "Natural Language Space to Code Entity Space: Standalone Server Mapping"
```mermaid
graph TD
    NLServer[""Standalone VLM Server Commands & Backends""] --> CodeKit[""mineru/kit/vlm_server""]
    CodeKit --> LlamaServer[""llama_cpp_server.py (main)""]
    CodeKit --> MlxServer[""mlx_vlm_server.py (main)""]
    CodeKit --> VllmServer[""vllm_server.py""]
    CodeKit --> LmdeployServer[""lmdeploy_server.py""]
    LlamaServer --> BinaryLocator[""llama_server_binary()""]
    LlamaServer --> DevicePolicy[""_device_policy()""]
    DevicePolicy --> ResolveLlamaDevice[""resolve_llama_device()""]
    ResolveLlamaDevice --> ResolveOnnxDevice[""resolve_onnx_device()""]
    MlxServer --> NativeRunner[""_run_native()""]
```
Sources: [mineru/kit/vlm_server/llama_cpp_server.py:75-82](), [mineru/kit/vlm_server/llama_cpp_server.py:21-22](), [mineru/model/runtime/llama_device.py:75-80](), [tests/unittest/test_llama_server_device_policy.py:41-58]()

Sources: [mineru/kit/vlm_server/llama_cpp_server.py:1-184](), [mineru/model/runtime/llama_device.py:1-130](), [tests/unittest/test_llama_cpp_server.py:1-588](), [tests/unittest/test_llama_server_device_policy.py:1-239](), [docs/next/model-assets.md:40-50]()

---

## 5. Concurrency, Batching & Memory Budgets

For local inference paths, execution throughput is bounded by sequence limits and memory constraints [mineru/model/vlm/runtime.py:90-98]().

- **Sequence Limits**: Active continuous batching sequences are capped to prevent memory exhaustion [mineru/model/vlm/runtime.py:90-98]().
- **Pixel & VRAM Budgeting**: Batch generators and execution engines query VRAM configurations to establish utilization fractions (`set_default_gpu_memory_utilization()`) and dynamic batch sizing (`set_default_batch_size()`) [mineru/model/vlm/engine_utils.py:94-130]() to ensure models run efficiently without triggering OOM errors.

Sources: [mineru/model/vlm/engine_utils.py:94-130](), [mineru/model/vlm/runtime.py:61-98]()

---

# Page: Document Library (doclib)

# Document Library (doclib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mineru/doclib/app.py](mineru/doclib/app.py)
- [mineru/doclib/background/ingest.py](mineru/doclib/background/ingest.py)
- [mineru/doclib/background/parse_server_health.py](mineru/doclib/background/parse_server_health.py)
- [mineru/doclib/background/watch.py](mineru/doclib/background/watch.py)
- [mineru/doclib/constants.py](mineru/doclib/constants.py)
- [mineru/doclib/server.py](mineru/doclib/server.py)
- [mineru/doclib/services/cleanup_svc.py](mineru/doclib/services/cleanup_svc.py)
- [mineru/doclib/services/config_svc.py](mineru/doclib/services/config_svc.py)
- [mineru/doclib/services/scan_svc.py](mineru/doclib/services/scan_svc.py)
- [mineru/doclib/types.py](mineru/doclib/types.py)
- [mineru/parser/__init__.py](mineru/parser/__init__.py)
- [mineru/parser/tier.py](mineru/parser/tier.py)
- [tests/unittest/test_doclib_app_startup.py](tests/unittest/test_doclib_app_startup.py)
- [tests/unittest/test_doclib_cache_semantics.py](tests/unittest/test_doclib_cache_semantics.py)
- [tests/unittest/test_doclib_interface_contract.py](tests/unittest/test_doclib_interface_contract.py)
- [tests/unittest/test_doclib_progressive_reading.py](tests/unittest/test_doclib_progressive_reading.py)

</details>



The `doclib` subsystem provides a stateful local document library daemon in MinerU 4.x. It coordinates file ingestion, background scanning, task queuing, multi-tier document parsing caching, SQLite-backed relational storage, full-text search, and local telemetry reporting. Acting as the core local state center, it exposes a FastAPI-driven REST interface accessible via Unix Domain Sockets (UDS) or TCP loopback transports [mineru/doclib/server.py:156-198]().

### Doclib Core Architecture

Title: "DoclibCoreArchitecture"

```mermaid
graph TD
    ClientApp["mineru.doclib.client:DoclibClient"] -->|"UDS or TCP"| ServerApp["mineru.doclib.server:DoclibServer"]
    ServerApp --> ParseExecSvc["mineru.doclib.services.parse_execution_svc:ParseExecutionService"]
    ServerApp --> SearchSvc["mineru.doclib.services.search_svc:SearchService"]
    ServerApp --> ConfigSvc["mineru.doclib.services.config_svc:ConfigService"]
    ParseExecSvc --> DBManager["mineru.doclib.core.db:DatabaseManager"]
    SearchSvc --> FTSMgr["mineru.doclib.core.fts:FTSManager"]
    ParseExecSvc --> HealthCheck["mineru.doclib.background.parse_server_health:ParseServerHealthCheck"]
    ServerApp --> Telemetry["mineru.doclib.telemetry:TelemetryService"]
```
Sources: [mineru/doclib/server.py:156-198](), [mineru/doclib/app.py:45-120](), [mineru/doclib/core/db.py](), [mineru/doclib/core/fts.py](), [mineru/doclib/background/parse_server_health.py:23-45]()

---

## 4.1 Doclib Server & Lifecycle

The server lifecycle management handles application initialization, background task orchestration, transport binding (UDS and TCP), and process health monitoring. The `DoclibServer` class in `mineru/doclib/server.py` initializes the FastAPI application and defines REST API routes via method decorations [mineru/doclib/server.py:156-198](). It manages startup and shutdown lifespan events through `create_app` in `mineru/doclib/app.py`, initializing background worker pools such as `IngestWorkerPool`, `WatchLoop`, `Compaction`, and health checks [mineru/doclib/app.py:45-160](). Endpoint discovery files are used to communicate active transport coordinates to clients.

### Server Lifecycle & Transport Mapping

Title: "ServerLifecycleAndTransportMapping"

```mermaid
graph TD
    AppFactory["mineru.doclib.app:create_app"] --> ServerInit["mineru.doclib.server:DoclibServer"]
    ServerInit --> DBInit["mineru.doclib.core.db:DatabaseManager"]
    ServerInit --> ConfigInit["mineru.doclib.services.config_svc:ConfigService"]
    ServerInit --> IngestPool["mineru.doclib.background.ingest:IngestWorkerPool"]
    ServerInit --> HealthInst["mineru.doclib.background.parse_server_health:ParseServerHealthCheck"]
    HealthInst --> EndpointFile["EndpointDiscoveryFile"]
    EndpointFile --> TransportBind["TransportBindingUDSorTCP"]
    TransportBind --> ClientRef["mineru.doclib.client:DoclibClient"]
```
Sources: [mineru/doclib/server.py:156-198](), [mineru/doclib/app.py:45-160](), [mineru/doclib/background/parse_server_health.py:23-45]()

For details, see [Doclib Server & Lifecycle](#4.1).

Sources: [mineru/doclib/server.py:156-198](), [mineru/doclib/app.py:45-160]()

---

## 4.2 Parse Service, Cache Semantics & Compaction

Document ingestion and task queue coordination are managed by `ParseExecutionService` and ingestion pipelines [mineru/doclib/app.py:108-110](). Files are identified uniquely via SHA256 hashes and short IDs, and parsing results are cached per quality tier as parse batches [mineru/doclib/core/parse_artifacts.py](). The workflow handles checking existing parses, executing parse jobs, and managing cache hits or invalidation. The subsystem also implements background compaction of superseded parse batches to optimize storage and progressive reading through locators and cursors [tests/unittest/test_doclib_cache_semantics.py:35-120]().

### Parse and Cache Execution Flow

Title: "ParseAndCacheExecutionFlow"

```mermaid
graph TD
    FileIngest["mineru.doclib.services.ingest_svc:IngestService"] --> ComputeSha["ComputeSHA256AndExtractMetadata"]
    ComputeSha --> DbStore["mineru.doclib.core.db:DatabaseManager"]
    DbStore --> ParseEnsure["mineru.doclib.services.parse_execution_svc:ParseExecutionService"]
    ParseEnsure --> CheckCache["CheckExistingParseBatches"]
    CheckCache -- CacheHit --> ReturnCached["ReturnCachedParseResponse"]
    CheckCache -- CacheMiss --> CreateTask["CreateNewParseTask"]
    CreateTask --> IngestQueue["mineru.doclib.background.ingest:IngestWorkerPool"]
    IngestQueue --> ParseExec["ParseServerExecution"]
    ParseExec --> StoreBatch["StoreParseBatchAndMiddleJSON"]
    StoreBatch --> CompactionProc["mineru.doclib.background.compaction:Compaction"]
```
Sources: [mineru/doclib/app.py:95-110](), [mineru/doclib/background/ingest.py:83-100](), [tests/unittest/test_doclib_cache_semantics.py:35-120]()

For details, see [Parse Service, Cache Semantics & Compaction](#4.2).

Sources: [mineru/doclib/app.py:95-110](), [tests/unittest/test_doclib_cache_semantics.py:35-120]()

---

## 4.3 Storage, Search & Telemetry

Relational data storage and schema migrations are managed by `DatabaseManager` [mineru/doclib/core/db.py](), handling SQLite database initialization and transactions. Full-text search over indexed document contents is provided by `FTSManager` [mineru/doclib/core/fts.py](), leveraging SQLite's FTS5 engine. File I/O and source metadata extraction are handled by utility modules [mineru/doclib/core/file_io.py](). The telemetry subsystem records observation metrics and periodically flushes them to track operational usage [mineru/doclib/app.py:93-94]().

For details, see [Storage, Search & Telemetry](#4.3).

Sources: [mineru/doclib/core/db.py](), [mineru/doclib/core/fts.py](), [mineru/doclib/app.py:93-94]()

---

## 4.4 Parse Server Health & Managed Backends

The health and availability of local and remote parse servers are supervised by `ParseServerHealthCheck` in `mineru/doclib/background/parse_server_health.py` [mineru/doclib/background/parse_server_health.py:23-45](). This module probes `/v1/tiers` endpoints to evaluate server readiness, manages local parse-server subprocess lifecycles with error backoff strategies (`start_managed_parse_server`, `stop_managed_parse_server`), and exposes routing abstractions for API interactions [mineru/doclib/background/parse_server_health.py:143-187](). Clients interact with these managed backends transparently through the doclib client interface.

For details, see [Parse Server Health & Managed Backends](#4.4).

Sources: [mineru/doclib/background/parse_server_health.py:23-187]()

---

# Page: Doclib Server & Lifecycle

# Doclib Server & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/cli/mineru-server.md](docs/next/cli/mineru-server.md)
- [docs/next/decisions/0021-doclib-local-transport-discovery.md](docs/next/decisions/0021-doclib-local-transport-discovery.md)
- [docs/next/decisions/0035-doclib-persistent-token.md](docs/next/decisions/0035-doclib-persistent-token.md)
- [docs/next/sdk/doclib-client.md](docs/next/sdk/doclib-client.md)
- [mineru/__init__.py](mineru/__init__.py)
- [mineru/cli/commands/server.py](mineru/cli/commands/server.py)
- [mineru/cli/output.py](mineru/cli/output.py)
- [mineru/doclib/__init__.py](mineru/doclib/__init__.py)
- [mineru/doclib/app.py](mineru/doclib/app.py)
- [mineru/doclib/background/parse_server_health.py](mineru/doclib/background/parse_server_health.py)
- [mineru/doclib/endpoint.py](mineru/doclib/endpoint.py)
- [mineru/doclib/instance_lock.py](mineru/doclib/instance_lock.py)
- [mineru/doclib/server.py](mineru/doclib/server.py)
- [mineru/parser/__init__.py](mineru/parser/__init__.py)
- [mineru/parser/tier.py](mineru/parser/tier.py)
- [mineru/utils/_private_file_macos.py](mineru/utils/_private_file_macos.py)
- [mineru/utils/private_file.py](mineru/utils/private_file.py)
- [tests/unittest/test_doclib_app_startup.py](tests/unittest/test_doclib_app_startup.py)
- [tests/unittest/test_doclib_auth.py](tests/unittest/test_doclib_auth.py)
- [tests/unittest/test_doclib_cache_semantics.py](tests/unittest/test_doclib_cache_semantics.py)
- [tests/unittest/test_doclib_endpoint.py](tests/unittest/test_doclib_endpoint.py)
- [tests/unittest/test_doclib_instance_lock.py](tests/unittest/test_doclib_instance_lock.py)
- [tests/unittest/test_doclib_progressive_reading.py](tests/unittest/test_doclib_progressive_reading.py)
- [tests/unittest/test_private_file_macos.py](tests/unittest/test_private_file_macos.py)
- [tests/unittest/test_private_file_windows.py](tests/unittest/test_private_file_windows.py)
- [tests/unittest/test_sdk_exports.py](tests/unittest/test_sdk_exports.py)

</details>



This page covers the architecture and runtime lifecycle of the stateful local document library daemon (`doclib`). It details the FastAPI application factory (`create_app`), startup/shutdown lifespan hooks, background task orchestration, home ownership locks, endpoint discovery files supporting Unix Domain Sockets (UDS) and TCP transports, logging initialization, and the `DoclibServer` REST interface routes.

---

## 1. App Factory & Lifespan Management (`create_app`)

The stateful document library server is instantiated via the `create_app` factory function defined in `mineru/doclib/app.py`. It accepts an optional `Config` instance, initializes global and file logging systems, sets up an `AppState` container, and builds a FastAPI application backed by `DoclibServer`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AppInit["Application Initialization"] --> DBSetup["Database Setup & Schema Validation"]
        DBSetup --> CrashRecovery["Crash Recovery Rollbacks"]
    end

    subgraph "Code Entity Space"
        CA["create_app()"] --> SL["_setup_logging()"]
        SL --> DS["DoclibServer"]
        DS --> DM["DatabaseManager.initialize()"]
        DM --> AS["_assert_required_schema()"]
        AS --> CR["Database Execute Rollbacks"]
    end

    CA --> SL
    SL --> DS
    DS --> DM
    DM --> AS
    AS --> CR

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class CA,SL,DS,DM,AS,CR default;
```
*Figure 1: App Initialization and Lifespan Startup Sequence*

During the async lifespan startup phase, the application performs the following core bootstrapping actions:
1. Ensures data and SQLite database directories exist under `MINERU_HOME` `[mineru/doclib/app.py:80-84]()`.
2. Initializes the `DatabaseManager` and calls schema verification constraints (`_assert_required_schema`) `[mineru/doclib/app.py:85-87]()`.
3. Performs crash recovery rollbacks: clearing stale file leases, transitioning interrupted parses, and marking ungracefully terminated scans as failed `[mineru/doclib/app.py:121-139]()`.
4. Inspects the local parse server mode configuration (`parse_server.local.mode`). If configured to `managed`, it resolves the managed tier and invokes startup services to run the FastAPI parse-server subprocess `[mineru/doclib/app.py:141-158]()`.

Sources: `[mineru/doclib/app.py:45-160]`, `[tests/unittest/test_doclib_app_startup.py:36-50]()`

---

## 2. Startup & Shutdown Lifecycle Tasks

Once core services (`DatabaseManager`, `FTSManager`, `ConfigService`, `TelemetryService`, `IngestService`, `ParseQueueService`, `ParseExecutionService`, `ScanService`, `SearchService`, and `CleanupService`) are bound to `AppState`, the lifespan context spawns background worker pools and monitoring loops.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Workers["Background Worker Pools"] --> Watch["Directory Monitoring"]
        Workers --> ParseQ["Parse Queue Workers"]
        Workers --> IngestQ["Ingestion Workers"]
    end

    subgraph "Code Entity Space"
        AS["AppState"] --> IWP["IngestWorkerPool"]
        AS --> PWP["ParseWorkerPool"]
        AS --> SWP["ScanWorkerPool"]
        AS --> WL["WatchLoop"]
        AS --> DM["DeviceMonitor"]
        AS --> CP["Compaction"]
        AS --> TF["TelemetryFlushLoop"]
    end

    AS --> IWP
    AS --> PWP
    AS --> SWP
    AS --> WL
    AS --> DM

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class AS,IWP,PWP,SWP,WL,DM,CP,TF default;
```
*Figure 2: Background Task and Worker Pool Orchestration*

The background task ecosystem includes:
* **`IngestWorkerPool`**: Processes raw document file hashing, metadata extraction, and doc records in parallel `[tests/unittest/test_doclib_cache_semantics.py:38-38]()`.
* **`ParseWorkerPool`**: Executes document parsing workflows via local or remote parse servers `[mineru/doclib/app.py:65-65]()`.
* **`ScanWorkerPool` & `WatchLoop`**: Periodically scans watched folders and directory trees for file modifications, additions, or removals `[mineru/doclib/app.py:66-68]()`.
* **`DeviceMonitor`**: Monitors hardware accelerator health, memory pressure, and runtime metrics `[mineru/doclib/app.py:58-58]()`.
* **`Compaction`**: Background compaction service that merges overlapping or fragmented parse batches on disk `[mineru/doclib/app.py:57-57]()`.
* **`TelemetryFlushLoop`**: Flushes batched telemetry observations and metrics storage `[mineru/doclib/app.py:67-67]()`.

Sources: `[mineru/doclib/app.py:56-168]`, `[tests/unittest/test_doclib_cache_semantics.py:36-47]()`

---

## 3. Home Ownership Lock (`doclib_home_lock`)

To prevent multi-process data corruption and port/socket collision over a shared `MINERU_HOME`, `doclib` uses an exclusive file-system lock manager implemented in instance locking utilities.

* **`doclib_home_lock`**: Context manager that attempts to acquire an exclusive advisory lock file (`doclib.lock`) inside `MINERU_HOME` using file locking mechanisms `[mineru/doclib/instance_lock.py:1-50]()`.
* **`DoclibLockUnavailable`**: Raised when another `doclib` daemon or CLI command already holds the lock on the target home directory `[mineru/doclib/instance_lock.py:1-50]()`.
* **`build_doclib_home_owned_message`**: Generates informative error strings explaining that `MINERU_HOME` is locked by an active process, reporting the PID from `doclib.endpoint.json` when available without exposing internal lock file paths `[mineru/doclib/instance_lock.py:1-50]()`.

Sources: `[mineru/doclib/instance_lock.py:1-50]`, `[mineru/cli/commands/server.py:173-183]()`

---

## 4. Endpoint Discovery Files & Transports (UDS / TCP)

When the `doclib` server successfully acquires ownership and starts, it writes an endpoint discovery file (`doclib.endpoint.json`) allowing local CLI commands and SDK clients to locate the daemon without manual port configuration.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Startup["Server Startup"] --> Resolve["Transport Resolution"]
        Resolve --> WriteEndpoint["Write Endpoint Metadata"]
        WriteEndpoint --> ClientConnect["Client Connection Discovery"]
    end

    subgraph "Code Entity Space"
        DS["DoclibServer Startup"] --> ET["EndpointTransport Resolution"]
        ET --> WE["write_endpoint_file()"]
        WE --> DEP["doclib.endpoint.json"]
        DEP --> RE["read_endpoint_file()"]
        RE --> CCR["ClientConnectionResolver"]
        CCR --> UDS["Unix Domain Socket Transport"]
        CCR --> TCP["Loopback TCP Transport"]
    end

    DS --> ET
    ET --> WE
    WE --> DEP
    DEP --> RE
    RE --> CCR
    CCR --> UDS
    CCR --> TCP

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class DS,ET,WE,DEP,RE,CCR,UDS,TCP default;
```
*Figure 3: Endpoint Discovery and Transport Resolution Flow*

* **`EndpointTransport`**: Defines supported communication channels (Unix Domain Sockets and loopback TCP sockets) `[mineru/doclib/endpoint.py:1-50]()`.
* **`write_endpoint_file` / `read_endpoint_file`**: Atomically serializes and reads connection metadata (PID, server ID, transports list) to/from the `MINERU_HOME` directory `[mineru/doclib/endpoint.py:1-50]()`, `[mineru/cli/commands/server.py:20-20]()`.
* **`remove_endpoint_file`**: Cleans up the discovery descriptor during graceful server shutdown `[mineru/doclib/endpoint.py:1-50]()`.

Sources: `[mineru/doclib/app.py:27-27]`, `[mineru/doclib/endpoint.py:1-50]`, `[mineru/cli/commands/server.py:20-20]()`

---

## 5. Logging Setup

Logging configuration is managed through internal app setup routines, leveraging both standard library `logging` and `loguru`.

* **Global Log Level Configuration**: Configures standard streams and adjusts root log levels according to configuration schemas. Global log level management ensures that Loguru's default stderr sink and child processes inherit proper logging constraints `[mineru/doclib/app.py:25-26]`, `[mineru/utils/logger.py:1-50]()`.
* **Rotating File Handlers**: Attaches `RotatingFileHandler` instances to capture application logs, stdout/stderr streams from managed parse servers, and access logs without unbounded disk consumption `[mineru/doclib/background/parse_server_health.py:125-141]()`.

Sources: `[mineru/doclib/app.py:22-26]`, `[mineru/utils/logger.py:1-50]`, `[mineru/doclib/background/parse_server_health.py:125-141]()`, `[tests/unittest/test_doclib_app_startup.py:27-35]()`

---

## 6. `DoclibServer` REST Routes & Interface Integration

`DoclibServer` exposes a FastAPI REST API application. It maps incoming HTTP requests to underlying database repositories, search indexes, and parsing services `[mineru/doclib/server.py:157-203]()`.

### Key Route Categories
1. **System & Health**: `/api/v1/health`, `/api/v1/status`, `/api/v1/shutdown` `[mineru/doclib/server.py:205-250]()`
2. **Configuration**: Get, set, and reset endpoints under `/api/v1/configs/{key}` `[mineru/doclib/server.py:300-380]()`
3. **Ingestion & Parsing**: Document ingestion, parse job triggering, and progress tracking under `/api/v1/parse`, `/api/v1/files`, and `/api/v1/parses` `[mineru/doclib/server.py:400-550]()`
4. **Content & Reading**: Progressive chunk reading, content export, and locator-based retrieval under `/api/v1/docs` `[mineru/doclib/server.py:600-750]()`
5. **Search & Discovery**: Full-text search (`/api/v1/search`) and filename lookup (`/api/v1/find`) `[mineru/doclib/server.py:800-900]()`
6. **Watch & Scan**: Directory watch target registration and scan triggers under `/api/v1/watch` and `/api/v1/scans` `[mineru/doclib/server.py:950-1100]()`

Sources: `[mineru/doclib/server.py:157-203]`

---

# Page: Parse Service, Cache Semantics & Compaction

# Parse Service, Cache Semantics & Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/cli/mineru-read.md](docs/next/cli/mineru-read.md)
- [docs/next/decisions/0012-doclib-block-locator.md](docs/next/decisions/0012-doclib-block-locator.md)
- [docs/next/decisions/0014-mineru-read-command.md](docs/next/decisions/0014-mineru-read-command.md)
- [mineru/cli/commands/read.py](mineru/cli/commands/read.py)
- [mineru/doclib/app.py](mineru/doclib/app.py)
- [mineru/doclib/background/compaction.py](mineru/doclib/background/compaction.py)
- [mineru/doclib/background/parse_server_health.py](mineru/doclib/background/parse_server_health.py)
- [mineru/doclib/base.py](mineru/doclib/base.py)
- [mineru/doclib/client.py](mineru/doclib/client.py)
- [mineru/doclib/server.py](mineru/doclib/server.py)
- [mineru/doclib/services/parse_policy.py](mineru/doclib/services/parse_policy.py)
- [mineru/parser/__init__.py](mineru/parser/__init__.py)
- [mineru/parser/base.py](mineru/parser/base.py)
- [mineru/parser/tier.py](mineru/parser/tier.py)
- [tests/unittest/doclib_test_utils.py](tests/unittest/doclib_test_utils.py)
- [tests/unittest/test_cli_parse_full_document.py](tests/unittest/test_cli_parse_full_document.py)
- [tests/unittest/test_doclib_app_startup.py](tests/unittest/test_doclib_app_startup.py)
- [tests/unittest/test_doclib_architecture.py](tests/unittest/test_doclib_architecture.py)
- [tests/unittest/test_doclib_cache_semantics.py](tests/unittest/test_doclib_cache_semantics.py)
- [tests/unittest/test_doclib_ingest_service.py](tests/unittest/test_doclib_ingest_service.py)
- [tests/unittest/test_doclib_legacy_page_ranges.py](tests/unittest/test_doclib_legacy_page_ranges.py)
- [tests/unittest/test_doclib_managed_tier_transition.py](tests/unittest/test_doclib_managed_tier_transition.py)
- [tests/unittest/test_doclib_progressive_reading.py](tests/unittest/test_doclib_progressive_reading.py)
- [tests/unittest/test_middle_json_validator.py](tests/unittest/test_middle_json_validator.py)
- [tests/unittest/test_parse_result_contract.py](tests/unittest/test_parse_result_contract.py)

</details>



## Purpose & Scope
This page details the implementation of the document library (`doclib`) parse service, ingestion pipelines, task queue mechanics, content identity via SHA-256 and `short_id`, per-tier parse batch caching on disk, cache invalidation and supersession, background compaction of overlapping or adjacent parse batches [mineru/doclib/background/compaction.py:1-3](), and progressive reading supported by content locators, cursors, and the `mineru read` command workflow [mineru/doclib/server.py:179-185]().

Sources: `mineru/doclib/background/compaction.py`(), `mineru/doclib/server.py`()

---

## 1. ParseService Ingestion, Task Queue & Identity (`sha256` / `short_id`)

The `ParseQueueService` and `IngestService` classes coordinate document ingestion, metadata extraction, content hashing, identity assignment, and parse task scheduling within the doclib daemon [mineru/doclib/app.py:95-107]().

### Ingestion & Metadata Flow
When a file is introduced into the document library (via explicit scan, watch loop, or parse request), `IngestService` computes its immutable content identifier (`sha256`) and lightweight metadata via file system utilities [mineru/doclib/app.py:95-97]().

1. **SHA-256 Computation**: `ingest_svc.ingest_file()` computes content hashes [tests/unittest/test_doclib_ingest_service.py:99]().
2. **File Statistics**: `get_file_stat()` captures file size (`size_bytes`) and modification timestamp (`mtime_ms`) [tests/unittest/test_doclib_cache_semantics.py:50]().
3. **Metadata Extraction**: `build_metadata()` from `docvortex` constructs structural metadata [tests/unittest/test_doclib_cache_semantics.py:19]().
4. **Identity & Record Creation**: `ingest_svc.ingest_file()` ensures a document record exists in the `docs` table, provisioning a unique `short_id` for new entries [tests/unittest/test_doclib_ingest_service.py:99]().

### Task Queue & States
Parse requests are managed through the `parses` database table. Task status transitions follow a strict lifecycle defined by string constants:
- `pending`: Task is queued for execution (`PARSE_STATUS_PENDING`) [mineru/doclib/server.py:71]().
- `parsing`: Worker has locked the task and is actively executing extraction/inference (`PARSE_STATUS_PARSING`) [mineru/doclib/server.py:70]().
- `done`: Parsing successfully completed, and result batches are persisted to disk (`PARSE_STATUS_DONE`) [mineru/doclib/server.py:68]().
- `failed`: Parsing encountered an error (`PARSE_STATUS_FAILED`) [mineru/doclib/server.py:69]().
- `superseded`: The batch has been replaced by a newer parse run or compaction pass (`PARSE_STATUS_SUPERSEDED`) [mineru/doclib/server.py:72]().

### Diagram: Ingestion to Parse Queue Pipeline (Code Entity Mapping)
```mermaid
graph TD
    IngestReq["Client Ingestion Request"] --> IngestSvc["IngestService.ingest_file() [mineru/doclib/app.py]"]
    IngestSvc --> HashComp["compute_sha256_and_stats() [mineru/doclib/core/file_io.py]"]
    HashComp --> MetaExt["build_metadata() [mineru/integrations/docvortex.py]"]
    MetaExt --> DBEnsure["DatabaseManager.execute() [mineru/doclib/core/db.py]"]
    DBEnsure -- "New Document" --> GenId["Provision short_id & INSERT INTO docs"]
    DBEnsure -- "Existing Document" --> UpdateFile["UPDATE files SET ..."]
    GenId --> QueueTask["ParseQueueService.enqueue() [mineru/doclib/app.py]"]
    UpdateFile --> QueueTask
    QueueTask --> ParseTable["INSERT INTO parses (status=PARSE_STATUS_PENDING)"]

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class IngestSvc,HashComp,MetaExt,DBEnsure,GenId,UpdateFile,QueueTask,ParseTable code;
```
Sources: `mineru/doclib/app.py`(), `mineru/doclib/server.py`(), `mineru/doclib/core/file_io.py`(), `tests/unittest/test_doclib_ingest_service.py`(), `tests/unittest/test_doclib_cache_semantics.py`()

---

## 2. Per-Tier Parse Batch Caching on Disk & Invalidation / Supersession

To avoid redundant inference overhead across different user interactions and API calls, parsed document output is cached per quality tier (`flash`, `basic`, `standard`, `advanced`) and per page range [mineru/doclib/background/compaction.py:137-140]().

### Disk Layout & Naming
Parse batches are serialized into JSON files stored within the document library data directory. The path for a given parse batch is resolved via `parse_batch_json_path()`, incorporating the document's SHA-256 hash, the quality tier, the target page range, and the completion timestamp [mineru/doclib/background/compaction.py:21]().

### Invalidation & Supersession Semantics
- **Re-parsing**: When a user requests a document parse with a tier or page range that overlaps existing records, the system transitions older matching parse rows to `PARSE_STATUS_SUPERSEDED` [mineru/doclib/background/compaction.py:24]().
- **File Modification**: If a watched or scanned file changes on disk (detected via `mtime_ms` or size mismatch), dependent parse records are invalidated, requiring fresh extraction via `IngestService` [mineru/doclib/background/ingest.py:100-101]().
- **Atomic Batches**: Stale batch files on disk are pruned during compaction or explicit cleanup routines (`CleanupService`) once database references are updated [mineru/doclib/services/cleanup_svc.py:29]().

Sources: `mineru/doclib/background/compaction.py`(), `mineru/doclib/background/ingest.py`(), `mineru/doclib/services/cleanup_svc.py`()

---

## 3. Background Compaction of Overlapping Batches (`Compaction`)

Over time, incremental parse requests for different page ranges result in a fragmented set of parse batch records in the `parses` table and on disk. The background `Compaction` service merges these overlapping or adjacent done parse batches to keep the table lean and speed up sequential reads [mineru/doclib/background/compaction.py:1-3]().

### Compaction Algorithm Flow
1. **Detection**: `Compaction._compact()` scans for all `(sha256, tier)` pairs that have multiple `done` parse batches (`COUNT(*) > 1`) [mineru/doclib/background/compaction.py:52-60]().
2. **Payload Loading**: `Compaction._load_batch_payloads()` reads existing batch JSON files, parses their middle representation, and aggregates page contents by 0-based `page_idx` [mineru/doclib/background/compaction.py:136-160](). The `read_cached_middle_json` helper handles supported historical batch formats [mineru/doclib/background/compaction.py:17]().
3. **Range Merging**: All covered page numbers across batches are collected and normalized into continuous page ranges using `format_page_range()` [mineru/doclib/background/compaction.py:84-93](). If the number of resulting merged ranges is not strictly less than the original row count, compaction is skipped [mineru/doclib/background/compaction.py:95-97]().
4. **Atomic Swap**: The background worker writes out the consolidated batch JSON files, deletes the old database rows, inserts the new consolidated `done` rows in an atomic transaction, and purges obsolete individual JSON files from disk [mineru/doclib/background/compaction.py:98-127]().

### Diagram: Compaction Execution Architecture (Code Entity Mapping)
```mermaid
graph TD
    CompRun["Compaction.run() [mineru/doclib/background/compaction.py]"] --> CompAction["Compaction._compact()"]
    CompAction --> QueryGroup["fetchall() SELECT sha256, tier FROM parses WHERE status=DONE GROUP BY sha256, tier HAVING COUNT(*) > 1"]
    QueryGroup --> CompDocTier["Compaction._compact_doc_tier(sha256, tier)"]
    CompDocTier --> LoadPay["Compaction._load_batch_payloads()"]
    LoadPay --> ReadCache["read_cached_middle_json() [mineru/doclib/core/middle_json.py]"]
    ReadCache --> MergeRanges["format_page_range() [mineru/parser/page_range.py]"]
    MergeRanges --> CheckBenefit{"len(merged_ranges) < len(rows)?"}
    CheckBenefit -- No --> Skip["Return 0 (No benefit)"]
    CheckBenefit -- Yes --> WriteComp["Compaction._write_compacted_json_files()"]
    WriteComp --> AtomicDB["DatabaseManager.execute() DELETE old parses & INSERT new ranges"]
    AtomicDB --> CleanDisk["Compaction._delete_obsolete_json_files()"]

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class CompRun,CompAction,QueryGroup,CompDocTier,LoadPay,ReadCache,MergeRanges,CheckBenefit,Skip,WriteComp,AtomicDB,CleanDisk code;
```
Sources: `mineru/doclib/background/compaction.py`(), `mineru/doclib/core/middle_json.py`(), `mineru/parser/page_range.py`()

---

## 4. Progressive Reading with Locators and Cursors (`mineru read`)

To support efficient streaming, UI preview rendering, and LLM agent consumption of large documents without loading entire payloads into memory at once, the doclib server provides progressive reading features driven by **locators** and **cursors** [mineru/doclib/services/content_read_svc.py:53-59]().

### Locator-First Reading Architecture
The `mineru read` command and `DoclibServer.get_doc_content()` interface allow clients to query parsed content by stable locators rather than file paths [mineru/doclib/server.py:187-203]().
- **Locator Syntax**: Locators support granularity from document level down to block and character offsets. The `_LocatorParts` class parses these locators [mineru/doclib/services/content_read_svc.py:55]().
- **Continuation Cursors**: Responses include `next_request` objects containing pagination or cursor tokens (`after`) so consumers can continue reading chunk by chunk via `_locator_after()` [mineru/doclib/services/content_read_svc.py:58-59]().

### Diagram: Progressive Reading and Locator Flow
```mermaid
graph TD
    CLIRead["mineru read CLI / DoclibServer.get_doc_content()"] --> ReadSvc["ContentReadService.read_content() [mineru/doclib/services/content_read_svc.py]"]
    ReadSvc --> ParseLocator["_LocatorParts parsing"]
    ParseLocator --> LoadBatches["load_pages_from_done_batches() [mineru/doclib/core/parse_artifacts.py]"]
    LoadBatches --> FilterPages["filter_pages_by_user_range()"]
    FilterPages --> ReadPlan["Construct _ReadPlan"]
    ReadPlan --> RenderMarkdown["_render_progressive_markdown()"]
    RenderMarkdown --> NextReq["_next_content_request() / _locator_after()"]
    NextReq --> Response["Return DocContentResponse"]

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class CLIRead,ReadSvc,ParseLocator,LoadBatches,FilterPages,ReadPlan,RenderMarkdown,NextReq,Response code;
```
Sources: `mineru/doclib/server.py`(), `mineru/doclib/services/content_read_svc.py`(), `mineru/doclib/core/parse_artifacts.py`()

---

# Page: Storage, Search & Telemetry

# Storage, Search & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/cli/mineru-library.md](docs/next/cli/mineru-library.md)
- [docs/next/metadata.md](docs/next/metadata.md)
- [mineru/cli/commands/search.py](mineru/cli/commands/search.py)
- [mineru/doclib/core/db.py](mineru/doclib/core/db.py)
- [mineru/doclib/core/file_io.py](mineru/doclib/core/file_io.py)
- [mineru/doclib/core/fts.py](mineru/doclib/core/fts.py)
- [mineru/doclib/migrations/001_init.sql](mineru/doclib/migrations/001_init.sql)
- [mineru/doclib/migrations/002_invalidate_legacy_tiers.sql](mineru/doclib/migrations/002_invalidate_legacy_tiers.sql)
- [mineru/doclib/services/search_svc.py](mineru/doclib/services/search_svc.py)
- [mineru/filetypes.py](mineru/filetypes.py)
- [mineru/parser/file_type.py](mineru/parser/file_type.py)
- [tests/unittest/test_doclib_file_io.py](tests/unittest/test_doclib_file_io.py)
- [tests/unittest/test_doclib_find_pagination.py](tests/unittest/test_doclib_find_pagination.py)
- [tests/unittest/test_doclib_migrations.py](tests/unittest/test_doclib_migrations.py)
- [tests/unittest/test_doclib_page_selection.py](tests/unittest/test_doclib_page_selection.py)
- [tests/unittest/test_doclib_telemetry_core.py](tests/unittest/test_doclib_telemetry_core.py)
- [tests/unittest/test_filetypes.py](tests/unittest/test_filetypes.py)
- [tests/unittest/test_source_metadata.py](tests/unittest/test_source_metadata.py)

</details>



## Purpose and Scope

This page documents the data storage, search capabilities, file I/O operations, metadata extraction, and telemetry subsystems of the MinerU document library (`doclib`). The scope covers the SQLite-backed `DatabaseManager` and schema migrations [mineru/doclib/core/db.py:53-126](), FTS5 full-text search virtual tables and CJK tokenization [mineru/doclib/core/fts.py:23-139](), source file metadata extraction delegating to `docvortex` [mineru/doclib/core/file_io.py:120-136](), full-text and filename search services [mineru/doclib/services/search_svc.py:22-173](), and the offline-aggregated telemetry subsystem featuring local metrics recording, HMAC-signed payload serialization, and periodic flush loops [tests/unittest/test_doclib_telemetry_core.py:35-185]().

---

## 1. SQLite DatabaseManager & Migrations

The stateful document library daemon relies on SQLite for persistent storage, using `aiosqlite` to provide asynchronous execution wrappers around SQLite connections [mineru/doclib/core/db.py:1-12](). 

### Concurrency and Transaction Management

The `DatabaseManager` class governs database connections [mineru/doclib/core/db.py:53-62](). It uses per-operation connections for concurrent reads while serializing write operations through an asynchronous lock (`asyncio.Lock`) [mineru/doclib/core/db.py:53-60](). 

During initialization (`DatabaseManager.initialize`), WAL (Write-Ahead Logging) mode is activated along with performance tuning pragmas [mineru/doclib/core/db.py:63-83](). If a custom `SQLiteConfig` is absent, default pragmas are applied [mineru/doclib/core/db.py:106-120]():
* `journal_mode=WAL` [mineru/doclib/core/db.py:69]()
* `synchronous=NORMAL` (via `sqlite_cfg.synchronous`) [mineru/doclib/core/db.py:113]()
* `mmap_size=268435456` (via `sqlite_cfg.mmap_size`) [mineru/doclib/core/db.py:114]()
* `cache_size=-20000` (via `sqlite_cfg.cache_size`) [mineru/doclib/core/db.py:115]()
* `temp_store=MEMORY` [mineru/doclib/core/db.py:116]()

Title: "Database Concurrency and Execution Flow"
```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space: Database Operations"]
    DatabaseManager["DatabaseManager"] --> Conn["_connect()"]
    Conn --> WAL["PRAGMA journal_mode=WAL"]
    Conn --> Retry["_run_with_retry()"]
    Retry --> Op["_with_connection(write=True/False)"]
    Op --> WriteLock["_write_lock (asyncio.Lock)"]
    Op --> Aiosqlite["aiosqlite.Connection"]
    end
```
Sources: [mineru/doclib/core/db.py:53-150]()

### Schema Versioning & Migrations

Database initialization checks the `_migrations` tracking table against `SCHEMA_VERSION = 2` [mineru/doclib/core/db.py:17](). Fresh databases bootstrap from the initial DDL script `001_init.sql` [mineru/doclib/core/db.py:24-34](), followed by incremental execution of registered migrations [mineru/doclib/core/db.py:75-83]().

The `_migrations` table tracks applied schema versions [mineru/doclib/migrations/001_init.sql:175-179](). Migrations execute sequentially and record their version alongside timestamps [mineru/doclib/core/db.py:75-83](). Default exclusion rules and configuration defaults are seeded during initialization [mineru/doclib/core/db.py:84-97]().

Sources: [mineru/doclib/core/db.py:1-126](), [mineru/doclib/migrations/001_init.sql:1-179]()

---

## 2. File I/O & Source Metadata

File ingestion begins with hashing, stat collection, and metadata extraction. These routines reside in `mineru/doclib/core/file_io.py` [mineru/doclib/core/file_io.py:1-146]().

### Hashing and Stat Extraction

*   **SHA-256**: Computed asynchronously in thread workers using 64KB read chunks to prevent blocking the event loop (`compute_sha256`) [mineru/doclib/core/file_io.py:33-43]().
*   **File Stats**: `get_file_stat` queries filesystem attributes (`st_size`, `st_mtime`) returning a frozen `FileStat` dataclass with millisecond-precision modification times [mineru/doclib/core/file_io.py:48-59]().

### Metadata Extraction Boundary

Metadata extraction delegates document inspection to the shared `docvortex` parsing library [mineru/doclib/core/file_io.py:120-136](). Plain text and image extensions bypass document structure extraction [mineru/doclib/core/file_io.py:125-126](). 

Extracted properties are mapped via `metadata_to_doclib` [mineru/doclib/core/file_io.py:79-117]() and truncated strictly at the database boundary according to defined character limits [mineru/doclib/core/file_io.py:16-20]():
*   `title`: 500 characters (`TRUNC_TITLE`) [mineru/doclib/core/file_io.py:17]()
*   `author`: 200 characters (`TRUNC_AUTHOR`) [mineru/doclib/core/file_io.py:18]()
*   `subject`: 1000 characters (`TRUNC_SUBJECT`) [mineru/doclib/core/file_io.py:19]()
*   `keywords`: 1000 characters (`TRUNC_KEYWORDS`) [mineru/doclib/core/file_io.py:20]()

The `metadata_to_doclib` function also handles specific file types like `doc`, `docx`, `rtf`, `odt`, `ods`, `odp` by adjusting `page_count` for reflowable documents [mineru/doclib/core/file_io.py:103-107](). Errors during metadata extraction from `docvortex` are caught and re-raised as `MetadataExtractionError` [mineru/doclib/core/file_io.py:129-130](), preserving the original error code [tests/unittest/test_doclib_file_io.py:58-69](). Partial metadata results with diagnostics are also handled, populating `error_code` and `error_msg` fields in `DoclibMetadata` [mineru/doclib/core/file_io.py:132-135](), [tests/unittest/test_doclib_file_io.py:71-85]().

Title: "File Ingestion and Metadata Pipeline"
```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space: File I/O & Metadata Pipeline"]
    extract_metadata["extract_metadata()"] --> compute_sha256["compute_sha256()"]
    extract_metadata --> get_file_stat["get_file_stat()"]
    extract_metadata --> DocVortex["docvortex.extract_metadata()"]
    DocVortex -- "DocumentMetadata | None" --> Mapper["metadata_to_doclib()"]
    Mapper --> Trunc["Truncation Limits (TRUNC_TITLE/TRUNC_AUTHOR)"]
    Trunc -- "DoclibMetadata" --> DBRow["DoclibMetadata TypedDict"]
    DocVortex -- "DocumentError" --> ErrorHandler["MetadataExtractionError"]
    DocVortex -- "Diagnostics" --> ErrorFields["error_code, error_msg"]
    end
```
Sources: [mineru/doclib/core/file_io.py:1-146](), [tests/unittest/test_doclib_file_io.py:1-102]()

---

## 3. Full-Text Search (FTS) Index & Search/Find Services

Local search capabilities are powered by SQLite FTS5 virtual tables defined in the initial migration script [mineru/doclib/migrations/001_init.sql:93-107]() and managed via `mineru/doclib/core/fts.py` [mineru/doclib/core/fts.py:45-139]().

### FTS Schema & Tokenization

Two primary virtual tables index content and filenames using the `unicode61` tokenizer [mineru/doclib/migrations/001_init.sql:93-107]():
1.  `fts_contents`: Indexes document text, titles, and authors, storing unindexed references (`sha256`, `tier`) [mineru/doclib/migrations/001_init.sql:93-100]().
2.  `fts_filenames`: Indexes file paths and extensions, storing unindexed `file_id` references [mineru/doclib/migrations/001_init.sql:102-107]().

Tokenization leverages `jieba` when available (`tokenize_for_index`, `tokenize_for_query`) joined with unit separator `FTS_SEP` [mineru/doclib/core/fts.py:23-35](). The helper `_literal_query_tokens` converts query strings into FTS5-safe literal quoted terms while preserving trailing prefix wildcards [mineru/doclib/core/fts.py:144-165]().

### SearchService Coordination

The `SearchService` class coordinates queries across these FTS tables and the core document tables [mineru/doclib/services/search_svc.py:22-26](). It provides two main operations:
*   `search`: Executes full-text content queries via `FTSManager.search`, filters by tier criteria (`_matches_tier`), deduplicates by SHA-256, and returns joined document metadata with snippets [mineru/doclib/services/search_svc.py:29-113]().
*   `search_filenames`: Queries `fts_filenames` across complete candidate batches, applies file status and extension filters, and pages through results [mineru/doclib/services/search_svc.py:117-173]().

Title: "Search and FTS Query Resolution"
```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space: Search & FTS Subsystem"]
    SearchService["SearchService.search()"] --> FtsSearch["FTSManager.search()"]
    FtsSearch --> TokenQuery["tokenize_for_query()"]
    TokenQuery --> LiteralTokens["_literal_query_tokens()"]
    LiteralTokens --> DBQuery["DatabaseManager.fetchall() on fts_contents"]
    DBQuery --> Dedup["SHA-256 Deduplication & Doc Join"]
    
    FilenameService["SearchService.search_filenames()"] --> FtsFilename["FTSManager.search_filenames()"]
    FtsFilename --> DBFilename["DatabaseManager.fetchall() on fts_filenames"]
    DBFilename --> BatchFilter["Batch Metadata Filter & Pagination"]
    end
```
Sources: [mineru/doclib/core/fts.py:1-176](), [mineru/doclib/services/search_svc.py:20-174](), [mineru/doclib/migrations/001_init.sql:93-107]()

---

## 4. Telemetry Subsystem

The telemetry subsystem collects anonymous usage statistics, performance indicators, and stability metrics within the `doclib` daemon [tests/unittest/test_doclib_telemetry_core.py:16-32](). It implements a local aggregation model with periodic background flushing [tests/unittest/test_doclib_telemetry_core.py:72-83]().

### Architecture & Data Flow

The telemetry system is designed as an independent module within `mineru/doclib/telemetry/` [tests/unittest/test_doclib_telemetry_core.py:16-30](). It consists of several key components:
*   `TelemetryStore`: Handles database read/write operations for `telemetry_state` and `telemetry_aggregates` tables [tests/unittest/test_doclib_telemetry_core.py:52-64]().
*   `TelemetryService`: The main entry point for recording metrics, managing consent, and triggering flushes [tests/unittest/test_doclib_telemetry_core.py:72-83]().
*   `TelemetryContext`: Uses `contextvars` to propagate source and caller information through the call stack [tests/unittest/test_doclib_telemetry_core.py:16-26]().

Title: "Telemetry Recording and Flush Pipeline"
```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space: Telemetry Recording & Flush Pipeline"]
    TelemetryService["TelemetryService.record_*()"] -- "TelemetryContext" --> TelemetryStore["TelemetryStore"]
    TelemetryStore --> DB[("sqlite: telemetry_aggregates")]
    DB -- "Aggregated Metrics" --> build_period_payload["build_period_payload()"]
    build_period_payload --> signed_headers["signed_headers()"]
    signed_headers --> Payload["Telemetry Payload Serialization"]
    end
```
Sources: [tests/unittest/test_doclib_telemetry_core.py:11-185](), [mineru/doclib/migrations/001_init.sql:154-174]()

### Core Components & Privacy Boundaries

*   `TelemetryStore` initializes installation IDs and default telemetry state (`TELEMETRY_ENABLED`) [tests/unittest/test_doclib_telemetry_core.py:52-64](). Disabling telemetry clears and blocks aggregates [tests/unittest/test_doclib_telemetry_core.py:124-141]().
*   Aggregation and bucket helpers (`duration_bucket`, `pages_bucket`, `file_size_bucket`, `results_bucket`) categorize metric values into predefined ranges [tests/unittest/test_doclib_telemetry_core.py:35-50]().
*   Payload serialization (`build_period_payload`, `compact_json_bytes`) and dimension hashing (`dimensions_hash`) ensure compact, order-stable payloads with HMAC signatures [tests/unittest/test_doclib_telemetry_core.py:144-162, 184-185]().

Sources: [tests/unittest/test_doclib_telemetry_core.py:1-185](), [mineru/doclib/migrations/001_init.sql:154-174]()

---

# Page: Parse Server Health & Managed Backends

# Parse Server Health & Managed Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/cli/mineru-read.md](docs/next/cli/mineru-read.md)
- [docs/next/decisions/0012-doclib-block-locator.md](docs/next/decisions/0012-doclib-block-locator.md)
- [docs/next/decisions/0014-mineru-read-command.md](docs/next/decisions/0014-mineru-read-command.md)
- [mineru/cli/commands/read.py](mineru/cli/commands/read.py)
- [mineru/doclib/app.py](mineru/doclib/app.py)
- [mineru/doclib/background/parse_server_health.py](mineru/doclib/background/parse_server_health.py)
- [mineru/doclib/base.py](mineru/doclib/base.py)
- [mineru/doclib/client.py](mineru/doclib/client.py)
- [mineru/doclib/server.py](mineru/doclib/server.py)
- [mineru/parser/__init__.py](mineru/parser/__init__.py)
- [mineru/parser/tier.py](mineru/parser/tier.py)
- [tests/unittest/task_test_utils.py](tests/unittest/task_test_utils.py)
- [tests/unittest/test_doclib_app_startup.py](tests/unittest/test_doclib_app_startup.py)
- [tests/unittest/test_doclib_cache_semantics.py](tests/unittest/test_doclib_cache_semantics.py)
- [tests/unittest/test_doclib_progressive_reading.py](tests/unittest/test_doclib_progressive_reading.py)
- [tests/unittest/test_engine_dead_lifecycle.py](tests/unittest/test_engine_dead_lifecycle.py)
- [tests/unittest/test_router_cascade.py](tests/unittest/test_router_cascade.py)
- [tests/unittest/test_task_file_states.py](tests/unittest/test_task_file_states.py)

</details>



## Purpose and Scope
This section details the supervision, health probing, and lifecycle management of local and remote parse servers within the MinerU document library (`doclib`) subsystem. It covers how `doclib` monitors parse-server health via periodic probes against `/v1/tiers`, manages local parse-server subprocesses using `subprocess.Popen` and `ManagedProcessControl` wrappers, handles port allocation and backoff behavior, and routes parsing requests through `DoclibClient` and remote API abstractions [mineru/doclib/background/parse_server_health.py:1-201](), [mineru/doclib/client.py:93-134]().

Sources: `mineru/doclib/background/parse_server_health.py`, `mineru/doclib/client.py`

---

## 1. ParseServerHealthCheck & Probing Mechanics
The health and readiness of local and remote parse servers are continuously tracked by background supervision loops defined in `mineru/doclib/background/parse_server_health.py`. 

The system models server health using distinct data structures: `ParseServerHealth`, `ProbeResult`, and `ProbeState` [mineru/doclib/parse_server_state.py:5-7](). 
- `ProbeResult`: Encapsulates the outcome of an HTTP probe, recording whether the server is `healthy`, the supported `tiers` list, and optional error states [mineru/doclib/parse_server_state.py:5]().
- `ProbeState`: Tracks the endpoint `url`, current `probe` outcome, and timestamps for the last probe, success, and failure [mineru/doclib/parse_server_state.py:6]().
- `ParseServerHealth`: Aggregates local and remote `ProbeState` instances, managed subprocess handles (`managed_proc`), process control metadata, and startup configuration state [mineru/doclib/parse_server_state.py:7]().

Probing targets the `/v1/tiers` endpoint of the parse-server over TCP loopback. Consecutive probing failures implement an incremental backoff step (`_FAILURE_BACKOFF_STEP_SEC`) capped at the default interval to ensure newly started servers are detected rapidly without flooding system logs [mineru/doclib/background/parse_server_health.py:34-38]().

### Diagram: Parse-Server Probing and State Supervision Architecture
```mermaid
graph TD
    subcode["Code Entity Space: mineru.doclib.background.parse_server_health"]
    StartApp["create_app()" --> mineru/doclib/app.py:45] --> InitHealth["ParseServerHealth" --> mineru/doclib/parse_server_state.py:7]
    InitHealth --> CheckMode{"local_mode == managed?"}
    CheckMode -->|Yes| StartProc["start_managed_parse_server()" --> mineru/doclib/background/parse_server_health.py:143]
    StartProc --> ProbeLoop["ParseServerHealthCheck Background Task"]
    ProbeLoop --> HTTPReq["GET /v1/tiers"]
    HTTPReq -->|Success| SetHealthy["ProbeResult(healthy=True, tiers=...)" --> mineru/doclib/parse_server_state.py:5]
    HTTPReq -->|Failure| SetBackoff["Incremental Failure Backoff (5s steps, capped at interval)" --> mineru/doclib/background/parse_server_health.py:34]
    SetHealthy --> UpdateState["Update ProbeState & ParseServerHealth" --> mineru/doclib/parse_server_state.py:6]
    SetBackoff --> UpdateState
```
Sources: `mineru/doclib/background/parse_server_health.py`, `mineru/doclib/app.py`, `mineru/doclib/parse_server_state.py`

---

## 2. Managed Local Parse-Server Subprocess Supervision
When the document library runs with `parse_server.local.mode` set to `managed`, `doclib` automatically spawns and supervises an independent local `api-server` subprocess during application startup [mineru/doclib/app.py:141-160]().

### Subprocess Initialization & Port Allocation
1. **Port Selection**: `select_available_managed_port()` checks TCP socket availability starting from the configured base port, respecting `strict_port` and probe range limits [mineru/doclib/background/parse_server_health.py:80-96]().
2. **Argument Assembly**: `api_server_args_for_tier()` constructs CLI arguments for the managed `api-server`, including the target deployment `--tier`, loopback `--host` and `--port`, `--preload-models`, and warning log levels [mineru/doclib/background/parse_server_health.py:61-74]().
3. **Subprocess Execution**: `start_managed_parse_server()` initializes the subprocess using `utf8_subprocess_env()` and `ManagedProcessControl` to preserve environment inheritance and manage termination lifecycles across platforms [mineru/doclib/background/parse_server_health.py:143-177](). Standard output and error streams are redirected to persistent log files handled via `open_managed_parse_server_logs()` [mineru/doclib/background/parse_server_health.py:125-141]().

### Diagram: Managed Subprocess Supervision Life Cycle
```mermaid
graph TD
    subcode["Code Entity Space: Lifecycle & Supervision"]
    DoclibStartup["create_app()" --> mineru/doclib/app.py:45] --> GetTier["get_managed_parse_server_tier()" --> mineru/doclib/background/parse_server_health.py:47]
    GetTier --> FindPort["select_available_managed_port()" --> mineru/doclib/background/parse_server_health.py:80]
    FindPort --> BuildArgs["api_server_args_for_tier()" --> mineru/doclib/background/parse_server_health.py:61]
    BuildArgs --> Spawn["start_managed_parse_server()" --> mineru/doclib/background/parse_server_health.py:143]
    Spawn --> Monitor["ParseServerHealthCheck Supervision Loop"]
    Monitor -->|Crash / Unhealthy| Restart["Restart Attempt (Max 3 Attempts)" --> mineru/doclib/background/parse_server_health.py:32]
```
Sources: `mineru/doclib/background/parse_server_health.py`, `mineru/doclib/app.py`

---

## 3. Remote API Routing & Backoff Behavior
Parsing requests submitted via `ParseRequest` can target local resources or be dispatched to remote parse endpoints [mineru/doclib/types.py:97-103](). 

- **Privacy & Mode Flags**: The request workflow checks whether remote routing is permitted by configuration or privacy rules.
- **API Key & URL Resolution**: Remote endpoints and API keys are resolved dynamically using `resolve_remote_api_key()` in coordination with `ConfigService` and environment variables [mineru/doclib/background/parse_server_health.py:25](), [mineru/doclib/remote_api.py:43]().
- **Error Propagation**: Unrecoverable configuration or model preload errors (such as missing dependencies, missing weights, or unavailable devices) are caught early and translated into structured error responses. The `TierDependencyError` class handles cases where required modules for a given deployment tier are missing [mineru/parser/tier.py:29-40](). The `required_modules_for_tier()` function determines necessary Python modules based on the deployment tier and VLM configuration [mineru/parser/tier.py:63-77](), while `missing_modules_for_tier()` inspects actual module presence [mineru/parser/tier.py:80-90](). Fatal engine failures like `EngineDeadError` are classified using `is_fatal_engine_error()` to trigger proper worker drain and recovery semantics [tests/unittest/test_engine_dead_lifecycle.py:18-32]().

Sources: `mineru/doclib/types.py`, `mineru/doclib/background/parse_server_health.py`, `mineru/parser/tier.py`, `tests/unittest/test_engine_dead_lifecycle.py`

---

## 4. Doclib Client & Remote API Abstractions
The synchronous `DoclibClient` class (`mineru.doclib.client.DoclibClient`) serves as the primary Python SDK interface for interacting with the stateful `doclib` daemon [mineru/doclib/client.py:95-107]().

### Key Client Abstractions
- **Transport Discovery**: `DoclibClient` discovers local endpoints using `$MINERU_HOME/doclib.endpoint.json`, supporting Unix Domain Sockets (UDS) and TCP loopback transports [mineru/doclib/client.py:117-122](), [mineru/doclib/endpoint.py:27]().
- **Parse Execution**: Methods like `ensure_parse()` accept a `ParseRequest` payload, normalizing page ranges via `normalize_page_range_input()` before dispatching HTTP POST requests to `/parses` [mineru/doclib/client.py:140-143]().
- **Status and Coverage Retrieval**: Methods such as `list_parses()`, `get_parse()`, and `get_server_status()` query parse execution records, worker pools, and server health metrics [mineru/doclib/client.py:133-137](), [mineru/doclib/client.py:146-171](), [mineru/doclib/client.py:174-175]().

### Diagram: Doclib Client & Parse Routing Data Flow
```mermaid
graph TD
    subcode["Code Entity Space: Client & Routing"]
    ClientCall["DoclibClient.ensure_parse()" --> mineru/doclib/client.py:140] --> Normalize["normalize_page_range_input()" --> mineru/parser/page_range.py:38]
    Normalize --> HTTPPost["POST /api/v1/parses (UDS or TCP)"]
    HTTPPost --> DoclibServerRoute["DoclibServer.ensure_parse()" --> mineru/doclib/server.py:205]
    DoclibServerRoute --> ParseSvc["ParseQueueService & ParseExecutionService" --> mineru/doclib/app.py:98]
    ParseSvc --> DispatchDecision{"Target Tier & Privacy"}
    DispatchDecision -->|Local Managed| LocalServer["Local Parse-Server Endpoint" --> mineru/doclib/background/parse_server_health.py:76]
    DispatchDecision -->|Remote API| RemoteServer["Remote V1 API Endpoint" --> mineru/doclib/remote_api.py:44]
```
Sources: `mineru/doclib/client.py`, `mineru/doclib/server.py`, `mineru/doclib/app.py`, `mineru/doclib/background/parse_server_health.py`, `mineru/parser/page_range.py`

---

# Page: CLI & Service Interfaces

# CLI & Service Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/reference/output_files.md](docs/en/reference/output_files.md)
- [docs/en/usage/cli_tools.md](docs/en/usage/cli_tools.md)
- [docs/en/usage/quick_usage.md](docs/en/usage/quick_usage.md)
- [docs/next/api/router.md](docs/next/api/router.md)
- [docs/next/cli/README.md](docs/next/cli/README.md)
- [docs/next/cli/mineru.md](docs/next/cli/mineru.md)
- [docs/zh/reference/output_files.md](docs/zh/reference/output_files.md)
- [docs/zh/usage/cli_tools.md](docs/zh/usage/cli_tools.md)
- [docs/zh/usage/quick_usage.md](docs/zh/usage/quick_usage.md)
- [mineru/kit/router/admin.py](mineru/kit/router/admin.py)
- [mineru/utils/i18n.py](mineru/utils/i18n.py)
- [pyproject.toml](pyproject.toml)
- [tests/unittest/test_cli_i18n.py](tests/unittest/test_cli_i18n.py)

</details>



This page provides a high-level overview of the user-facing entry points and service interfaces provided by MinerU. MinerU exposes two primary command trees (`mineru` and `mineru-kit`), self-hosted V1 REST API servers, asynchronous task and file-parse services, multi-GPU routers, a Gradio WebUI, and a programmatic Python SDK [docs/zh/usage/cli_tools.md:3](), [pyproject.toml:121-128](). 

As a parent page, it introduces each subsystem briefly and links to detailed child pages for complete specifications.

## Interface Overview & Natural Language Mapping

The system routes user intents from natural language commands and API requests down to specific command-line entry points and core library modules.

### Diagram 1: CLI Command Trees Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_LIB[""Personal Document Library CLI""]
        NL_KIT[""Stateless Toolkit & Services""]
    end

    subgraph "Code_Entity_Space"
        CLI_MAIN[""mineru.cli.main:main""]
        KIT_MAIN[""mineru.kit.main:main""]
        CLI_APP[""mineru.cli.main:app""]
        KIT_APP[""mineru.kit.main:app""]
    end

    NL_LIB --> CLI_MAIN
    CLI_MAIN --> CLI_APP
    NL_KIT --> KIT_MAIN
    KIT_MAIN --> KIT_APP

    CLI_MAIN --- [docs/next/cli/README.md:15]()
    CLI_APP --- [docs/next/cli/mineru.md:21-38]()
    KIT_MAIN --- [docs/next/cli/README.md:16]()
    KIT_APP --- [docs/next/cli/mineru-kit.md:1]()
```
Sources: [docs/next/cli/README.md:15](), [docs/next/cli/README.md:16](), [docs/next/cli/mineru.md:21-38](), [docs/next/cli/mineru-kit.md:1](), [pyproject.toml:121-128]()

### Diagram 2: Service and SDK Interface Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_API[""Self-Hosted V1 API / Router""]
        NL_SDK[""Programmatic Python SDK""]
    end

    subgraph "Code_Entity_Space"
        API_CMD[""mineru.kit.commands.api_server:main""]
        ROUTER_CMD[""mineru.kit.router.cli:main""]
        VLM_CMD[""mineru.kit.commands.vlm_server:main""]
        SDK_PARSE[""mineru.parser.mineru_parser:MinerUParser.parse""]
        SDK_PARSE_ASYNC[""mineru.parser.mineru_parser:MinerUParser.parse_async""]
    end

    NL_API --> API_CMD
    NL_API --> ROUTER_CMD
    NL_API --> VLM_CMD
    NL_SDK --> SDK_PARSE
    NL_SDK --> SDK_PARSE_ASYNC

    API_CMD --- [pyproject.toml:128]()
    ROUTER_CMD --- [pyproject.toml:124]()
    VLM_CMD --- [pyproject.toml:126]()
    SDK_PARSE --- [docs/en/reference/output_files.md:13]()
    SDK_PARSE_ASYNC --- [docs/en/reference/output_files.md:13]()
```
Sources: [pyproject.toml:124](), [pyproject.toml:126](), [pyproject.toml:128](), [docs/en/reference/output_files.md:13]()

---

## 5.1 mineru CLI (Document Library)

The `mineru` command-line interface serves as the personal document center and document-library client built for agent and interactive workflows [docs/zh/usage/cli_tools.md:3](). It maintains a local SQLite database, content-addressable caching, and search indices [docs/next/cli/mineru.md:63]().

Subcommands include `parse`, `read`, `scan`, `watch`, `search`, `find`, `usage`, `list`, `show`, `telemetry`, `server`, `config`, `invalidate`, `forget`, `cleanup`, and `version` [docs/next/cli/mineru.md:21-38](). It manages background daemon processes via `mineru server start`, status inspection, and stop routines [docs/zh/usage/cli_tools.md:18-20]().

For details, see [mineru CLI (Document Library)](#5.1).

Sources: [docs/zh/usage/cli_tools.md:3](), [docs/zh/usage/cli_tools.md:18-20](), [docs/next/cli/mineru.md:21-38](), [docs/next/cli/mineru.md:63](), [pyproject.toml:122]()

---

## 5.2 mineru-kit CLI (Stateless Toolkit)

The `mineru-kit` command-line interface provides stateless parsing, batch processing, model management, and service orchestration tools [docs/zh/usage/cli_tools.md:3](). Unlike the document library, it does not use the document-library database or cache [docs/next/cli/README.md:18]().

Top-level commands registered under the `typer.Typer` application include `parse`, `webui`, `api-server`, `vlm-server`, `router`, `models`, and `version` [docs/next/cli/mineru-kit.md:1](). Model weights can be inspected or downloaded via `mineru-kit models show` [docs/zh/usage/quick_usage.md:33](). Batch parsing is driven by `mineru-kit parse` with configurable tiers and formats [docs/zh/usage/cli_tools.md:64-66]().

For details, see [mineru-kit CLI (Stateless Toolkit)](#5.2).

Sources: [docs/zh/usage/cli_tools.md:3](), [docs/zh/usage/cli_tools.md:64-66](), [docs/zh/usage/quick_usage.md:33](), [docs/next/cli/README.md:18](), [docs/next/cli/mineru-kit.md:1](), [pyproject.toml:123]()

---

## 5.3 V1 REST API Server

MinerU provides a self-hosted FastAPI parse server via `mineru-kit api-server` [docs/zh/usage/cli_tools.md:74](). It exposes standardized endpoints under the `/v1/*` route space, covering health probes, tier capabilities, file uploads, asynchronous parse jobs, status tracking, cancellations, and content downloads [docs/zh/usage/cli_tools.md:77]().

The server uses internal abstractions like `FileStore` and `ExecutionStore` to manage persistence, source type handling, tier enforcement, and structured error responses.

For details, see [V1 REST API Server](#5.3).

Sources: [docs/zh/usage/cli_tools.md:74](), [docs/zh/usage/cli_tools.md:77](), [pyproject.toml:128]()

---

## 5.4 Router & Multi-Worker Deployment

The `mineru-kit router` acts as an orchestration proxy that manages a worker pool of upstream V1 parse servers [docs/zh/usage/cli_tools.md:112](). It performs resource accounting and proxies V1 requests across multiple local GPU workers or remote parse endpoints, enabling scalable multi-GPU deployments [docs/zh/usage/quick_usage.md:74-85](). Management routes are structured in `mineru/kit/router/admin.py` [mineru/kit/router/admin.py:1-113]().

### Diagram 3: Router to Worker Proxy Flow
```mermaid
graph TD
    subgraph "Client_Space"
        REQ[""V1 API Request""] --> ROUTER[""mineru-kit router""]
    end

    subgraph "Worker_Pool"
        W1[""Upstream Worker 1""]
        W2[""Upstream Worker 2""]
        WN[""Managed Local Worker""]

        ROUTER -- "Proxies requests" --> W1
        ROUTER -- "Proxies requests" --> W2
        ROUTER -- "Launches and proxies" --> WN
    end

    ROUTER --- [docs/zh/usage/cli_tools.md:112]()
    ROUTER --- [mineru/kit/router/admin.py:51-110]()
```
Sources: [docs/zh/usage/cli_tools.md:112](), [docs/zh/usage/quick_usage.md:74-85](), [mineru/kit/router/admin.py:51-110](), [pyproject.toml:124]()

For details, see [Router & Multi-Worker Deployment](#5.4).

Sources: [docs/zh/usage/cli_tools.md:112](), [docs/zh/usage/quick_usage.md:74-85]()

---

## 5.5 Gradio WebUI

The Gradio WebUI (`mineru-kit webui`) offers an interactive visual frontend for document parsing and inspection [docs/zh/usage/cli_tools.md:103](). It can manage a loopback local `api-server` instance or connect to an existing remote V1 service via API configuration [docs/zh/usage/cli_tools.md:106]().

It features tier and page-range controls, source document previewing, real-time status streaming, artifact downloads, and internationalization support.

For details, see [Gradio WebUI](#5.5).

Sources: [docs/zh/usage/cli_tools.md:103](), [docs/zh/usage/cli_tools.md:106](), [pyproject.toml:125]()

---

## 5.6 Python SDK

Developers can invoke MinerU capabilities programmatically via the `mineru.parser` module exports, which include `parse`, `parse_async`, `MinerUParser`, `MinerUApiParser`, and `ParseResult` [docs/en/reference/output_files.md:13](). Library access is supported through client abstractions, and error models are defined in `mineru/errors.py`.

For details, see [Python SDK](#5.6).

Sources: [docs/en/reference/output_files.md:13]()

---

## 5.7 Tasks API & file-parse Server

MinerU supports asynchronous batch manifest workflows via the `/v1/tasks` endpoints implemented under `mineru/tasks` (covering contracts, service execution, and HTTP transport layers). Additionally, it provides a synchronous single-file wrapper service via `mineru-kit file-parse-server`, allowing multipart file uploads to be processed synchronously by calling upstream tasks [docs/zh/usage/cli_tools.md:92-98]().

For details, see [Tasks API & file-parse Server](#5.7).

Sources: [docs/zh/usage/cli_tools.md:92-98]()

---

# Page: mineru CLI (Document Library)

# mineru CLI (Document Library)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/cli/mineru-library.md](docs/next/cli/mineru-library.md)
- [docs/next/cli/mineru-read.md](docs/next/cli/mineru-read.md)
- [docs/next/decisions/0012-doclib-block-locator.md](docs/next/decisions/0012-doclib-block-locator.md)
- [docs/next/decisions/0014-mineru-read-command.md](docs/next/decisions/0014-mineru-read-command.md)
- [docs/next/errors.md](docs/next/errors.md)
- [mineru/cli/commands/cleanup.py](mineru/cli/commands/cleanup.py)
- [mineru/cli/commands/config.py](mineru/cli/commands/config.py)
- [mineru/cli/commands/forget.py](mineru/cli/commands/forget.py)
- [mineru/cli/commands/invalidate.py](mineru/cli/commands/invalidate.py)
- [mineru/cli/commands/list_resources.py](mineru/cli/commands/list_resources.py)
- [mineru/cli/commands/parse.py](mineru/cli/commands/parse.py)
- [mineru/cli/commands/read.py](mineru/cli/commands/read.py)
- [mineru/cli/commands/scan.py](mineru/cli/commands/scan.py)
- [mineru/cli/commands/search.py](mineru/cli/commands/search.py)
- [mineru/cli/commands/show.py](mineru/cli/commands/show.py)
- [mineru/cli/commands/telemetry.py](mineru/cli/commands/telemetry.py)
- [mineru/cli/commands/watch.py](mineru/cli/commands/watch.py)
- [mineru/cli/main.py](mineru/cli/main.py)
- [mineru/cli/path_utils.py](mineru/cli/path_utils.py)
- [mineru/doclib/base.py](mineru/doclib/base.py)
- [mineru/doclib/client.py](mineru/doclib/client.py)
- [mineru/doclib/core/fts.py](mineru/doclib/core/fts.py)
- [mineru/doclib/services/search_svc.py](mineru/doclib/services/search_svc.py)
- [mineru/doclib/utils/path_utils.py](mineru/doclib/utils/path_utils.py)
- [mineru/errors.py](mineru/errors.py)
- [tests/unittest/test_cli_next_command_design.py](tests/unittest/test_cli_next_command_design.py)
- [tests/unittest/test_doclib_find_pagination.py](tests/unittest/test_doclib_find_pagination.py)
- [tests/unittest/test_doclib_page_selection.py](tests/unittest/test_doclib_page_selection.py)
- [tests/unittest/test_errors.py](tests/unittest/test_errors.py)

</details>



## Purpose and Scope
This page serves as the comprehensive technical reference for the user-facing `mineru` command-line interface (CLI) in MinerU 4.x. Unlike the stateless `mineru-kit` toolkit [mineru/kit/main.py:1-38](), the `mineru` CLI acts as an orchestration and management client for the stateful local document library daemon (`doclib`) [tests/unittest/test_cli_next_command_design.py:19-26](). It communicates with the doclib via `DoclibClient` to provide document parsing, progressive reading by stable locators, local library search, watch management, configuration overrides, and daemon lifecycle control [mineru/cli/main.py:78-93]().

Sources: [tests/unittest/test_cli_next_command_design.py:1-27](), [mineru/cli/commands/parse.py:1-13](), [mineru/kit/main.py:1-38](), [mineru/cli/main.py:78-93]()

---

## 1. Subcommand Architecture & Dispatch

The `mineru` CLI is built using Typer [tests/unittest/test_cli_next_command_design.py:16-26](). The root application uses `OrderedRootGroup` to enforce a strict product order of subcommands designed for interactive use and Agent-native progressive consumption [mineru/cli/main.py:25-49]().

### Subcommand Dispatch Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Parse["Parse a document"]
        NL_Read["Read content by locator"]
        NL_Search["Search document text"]
        NL_Config["Configure MinerU"]
    end

    subgraph "CodeEntitySpace"
        CLI_App["mineru/cli/main.py:app"]
        Cmd_Parse["mineru/cli/commands/parse.py:parse_cmd"]
        Cmd_Read["mineru/cli/commands/read.py:read_cmd"]
        Cmd_Search["mineru/cli/commands/search.py:search_cmd"]
        Cmd_Config["mineru/cli/commands/config.py:app"]
        Client["mineru/doclib/client.py:DoclibClient"]
    end

    NL_Parse --> CLI_App
    NL_Read --> CLI_App
    NL_Search --> CLI_App
    NL_Config --> CLI_App

    CLI_App --> Cmd_Parse
    CLI_App --> Cmd_Read
    CLI_App --> Cmd_Search
    CLI_App --> Cmd_Config

    Cmd_Parse --> Client
    Cmd_Read --> Client
    Cmd_Search --> Client
    Cmd_Config --> Client
```
Sources: [tests/unittest/test_cli_next_command_design.py:19-26](), [mineru/cli/commands/parse.py:78-102](), [mineru/cli/commands/search.py:29-33](), [mineru/cli/main.py:78-93]()

The complete root command registration sequence is tested and maintained in the test suite [tests/unittest/test_cli_next_command_design.py:141-161]():

| Subcommand | Module Reference | Purpose |
| :--- | :--- | :--- |
| `parse` | `mineru.cli.commands.parse` [tests/unittest/test_cli_next_command_design.py:19]() | Ingests and parses a document, returning initial content [mineru/cli/commands/parse.py:78-102]() |
| `read` | `mineru.cli.commands.read` [tests/unittest/test_cli_next_command_design.py:19]() | Reads parsed doclib content by a stable locator |
| `scan` | `mineru.cli.commands.scan` [tests/unittest/test_cli_next_command_design.py:21]() | Triggers a library scan task over files or directories |
| `watch` | `mineru.cli.commands.watch` [tests/unittest/test_cli_next_command_design.py:23]() | Manages automated directory watching rules |
| `search` | `mineru.cli.commands.search` [tests/unittest/test_cli_next_command_design.py:22]() | Performs full-text search (`fts_contents`) across indexed documents [mineru/cli/commands/search.py:29-33]() |
| `find` | `mineru.cli.commands.search` [tests/unittest/test_cli_next_command_design.py:22]() | Locates files by filename only (not document content) [mineru/cli/commands/search.py:47-59]() |
| `usage` | `mineru.cli.commands.usage` [mineru/cli/main.py:84]() | Show remote parse service usage and limits |
| `list` | `mineru.cli.commands.list_resources` [tests/unittest/test_cli_next_command_design.py:19]() | Lists doclib resource collections (`parses`, `scans`, `files`, `docs`) |
| `show` | `mineru.cli.commands.show` [tests/unittest/test_cli_next_command_design.py:19]() | Inspects detailed status for a file, doc, parse, or scan |
| `telemetry` | `mineru.cli.commands.telemetry` [tests/unittest/test_cli_next_command_design.py:19]() | Manages anonymous usage telemetry |
| `server` | `mineru.cli.commands.server` [tests/unittest/test_cli_next_command_design.py:19]() | Manages or checks the doclib and parse server daemon [mineru/cli/commands/server.py:30-30]() |
| `config` | `mineru.cli.commands.config` [tests/unittest/test_cli_next_command_design.py:19]() | Manages configuration overrides, exclusion rules, and parsing rules |
| `invalidate` | `mineru.cli.commands.invalidate` [mineru/cli/main.py:90]() | Invalidates cached parse results so the next run parses again |
| `forget` | `mineru.cli.commands.forget` [mineru/cli/main.py:89]() | Removes local db records for a path without touching source files |
| `cleanup` | `mineru.cli.commands.cleanup` [tests/unittest/test_cli_next_command_design.py:20]() | Cleans up deleted file records, orphan docs, and temp files |
| `version` | `mineru.cli.main` [mineru/cli/main.py:93]() | Prints MinerU and Python versions [tests/unittest/test_cli_next_command_design.py:115-120]() |

Sources: [tests/unittest/test_cli_next_command_design.py:19-23](), [tests/unittest/test_cli_next_command_design.py:141-161](), [mineru/cli/commands/parse.py:78-102](), [mineru/cli/commands/search.py:29-59](), [mineru/cli/commands/server.py:30-30](), [mineru/cli/main.py:78-93](), [tests/unittest/test_cli_next_command_design.py:115-120]()

---

## 2. Document Parsing & Progressive Reading (`parse`, `read`)

### `mineru parse`
The `mineru parse` command ensures a document is ingested and parsed into the local document library, then returns its first readable content chunk.
*   **Signatures & Options**: Accepts a file path argument [mineru/cli/commands/parse.py:79-80](), along with options like `--tier` (`flash`, `basic`, `standard`, `advanced`) [mineru/cli/commands/parse.py:81-85](), `-p / --pages` [mineru/cli/commands/parse.py:86-91](), `--after` [mineru/cli/commands/parse.py:92-92](), `--limit` [mineru/cli/commands/parse.py:93-93](), `--force` [mineru/cli/commands/parse.py:95-95](), `--remote` [mineru/cli/commands/parse.py:96-96](), and `--output` [mineru/cli/commands/parse.py:99-99]().
*   **Caching & Execution**: Queries local document library cache using the file's SHA256 and requested tier via `DoclibClient.ensure_parse()` [mineru/cli/commands/parse.py:163-171]().
*   **Agent Markers**: Appends structured continuation markers when output is truncated by character limits.

Sources: [mineru/cli/commands/parse.py:78-102](), [mineru/cli/commands/parse.py:163-171]()

### `mineru read`
The `mineru read` command fetches specific document contents directly using a stable library locator (e.g., `doc:ab12cd3/tier:basic/page:4`).
*   **Parameters**: Supports `--context` for neighboring pages/blocks, `--limit`, `-f / --format` (`markdown` or `image`), and `-o / --output` [mineru/cli/commands/read.py:26-38]().
*   **Image Rendering**: When `--format image` is specified, verifies file extensions and retrieves rendered layout image assets from the doclib [mineru/cli/commands/read.py:68-79]().

### Parsing and Reading Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_ParseInvoke["User invokes mineru parse"]
        NL_ReadInvoke["User invokes mineru read"]
    end

    subgraph "CodeEntitySpace"
        ParseCmd["mineru/cli/commands/parse.py:parse_cmd"]
        ParseCore["mineru/cli/commands/parse.py:_parse"]
        ReadCmd["mineru/cli/commands/read.py:read_cmd"]
        ReadCore["mineru/cli/commands/read.py:_read"]
        Client["mineru/doclib/client.py:DoclibClient"]
    end

    NL_ParseInvoke --> ParseCmd
    ParseCmd --> ParseCore
    ParseCore --> Client

    NL_ReadInvoke --> ReadCmd
    ReadCmd --> ReadCore
    ReadCore --> Client
```
Sources: [mineru/cli/commands/parse.py:78-103](), [mineru/cli/commands/read.py:26-53](), [mineru/doclib/client.py]()

Sources: [mineru/cli/commands/parse.py:78-103](), [mineru/cli/commands/read.py:26-53](), [docs/next/cli/mineru-read.md:1-192]()

---

## 3. Library Navigation & Management (`search`, `find`, `list`, `show`, `watch`, `scan`)

*   **`mineru search`**: Queries the full-text search index (`fts_contents`) across parsed document content. Supports filtering by `--tier`, `--min-tier`, and `--type` (file type) [mineru/cli/commands/search.py:19-30](). De-duplicates by SHA256 and returns snippets and file aliases [mineru/doclib/services/search_svc.py:47-48]().
*   **`mineru find`**: Performs fast filename matching against `fts_filenames` and file metadata without scanning internal text content [mineru/cli/commands/search.py:47-59]().
*   **`mineru list`**: Enumerates doclib resource collections (`parses`, `scans`, `files`, `docs`) with pagination and status filters [docs/next/cli/mineru-library.md:83-101]().
*   **`mineru show`**: Inspects detailed status for a specific resource (`file <path>`, `doc <id>`, `parse <id>`, `scan <id>`) [docs/next/cli/mineru-library.md:103-117]().
*   **`mineru watch`**: Manages directories for automatic scanning and indexing defaults [docs/next/cli/mineru-library.md:179-192]().
*   **`mineru scan`**: Triggers a library scan task over files or directories.

Sources: [mineru/cli/commands/search.py:19-59](), [mineru/doclib/services/search_svc.py:47-48](), [docs/next/cli/mineru-library.md:83-192]()

---

## 4. Configuration & Daemon Control (`config`, `server`)

### `mineru config`
Managed under `mineru/cli/commands/config.py`, the `config` subcommand tree provides fine-grained control over configuration overrides, exclusion rules, and parsing rules [docs/next/cli/mineru-library.md:146-175]().

*   **Configuration Overrides**: `mineru config set <key> <value>` and `mineru config unset <key>` modify local persistence stores via `DoclibClient` [docs/next/cli/mineru-library.md:165-168]().
*   **Rule Management**: Subgroups for `exclude-rules` and `parsing-rules` allow custom glob-based path filtering and tier assignment [docs/next/cli/mineru-library.md:169-174]().

Sources: [docs/next/cli/mineru-library.md:146-178]()

### `mineru server`
The `mineru server` command manages the lifecycle of the local `mineru` document library daemon [mineru/cli/commands/server.py:1-30]().
*   **`start`**: Initiates the server in the background, checking process status and acquiring a lock on `MINERU_HOME` [mineru/cli/commands/server.py:213-217](). Logs are directed to paths specified in configuration [mineru/cli/commands/server.py:217-220]().
*   **`stop`**: Signals the running server to terminate safely.
*   **`status`**: Reports server liveness, PID, and runtime metadata.

Sources: [mineru/cli/commands/server.py:1-30](), [mineru/cli/commands/server.py:213-220]()

---

## 5. Library Hygiene, Cleanup & Telemetry (`invalidate`, `forget`, `cleanup`, `telemetry`)

*   **`mineru cleanup`**: Subcommands include `deleted-files` (removes file rows marked as deleted), `orphan-docs` (removes unreferenced documents), and `temp` (cleans up stale temp files older than `--older-than` days) [docs/next/cli/mineru-library.md:193-223](). Defaults to dry-run mode unless `--no-dry-run` is specified.
*   **`mineru forget`**: Removes doclib database records for a specified file or directory path without deleting source files on disk [docs/next/cli/mineru-library.md:225-242]().
*   **`mineru invalidate`**: Marks cached parse results as invalid, forcing a re-parse on the next request [mineru/cli/main.py:90-90]().
*   **`mineru telemetry`**: Manages anonymous usage statistics collection with actions for `status`, `preview`, `enable`, `disable`, and `flush`.

Sources: [mineru/cli/main.py:90-90](), [docs/next/cli/mineru-library.md:193-242]()

---

## 6. Output Formatting, Path Utilities & Error Handling

*   **Output Primitives**: Located in `mineru/cli/output.py`, supporting standard Rich console rendering (`print_rich`), JSON serialization (`print_json`), and stderr error notification (`print_error`) with red formatting and clear guidance strings [mineru/cli/output.py:18-61]().
*   **Path Utilities**: `normalize_cli_path()` ensures input paths are resolved consistently across platforms [mineru/cli/commands/parse.py:50-52]().
*   **Error Model**: Aligned with OpenAI-compatible error envelopes (`type`, `code`, `message`, `param`) as defined in `mineru/errors.py` [mineru/errors.py:157-169]() and `docs/next/errors.md` [docs/next/errors.md:15-25](). The CLI handles local connection failures (such as `ServerNotRunningError`) by translating them into actionable error output [tests/unittest/test_errors.py:133-147](). The `error_type_for()` function maps specific error codes to broader categories like `invalid_request_error`, `engine_error`, or `api_error` [mineru/errors.py:142-143](), while `http_status_for()` assigns corresponding HTTP status codes [mineru/errors.py:150-154]().

Sources: [mineru/cli/output.py:18-61](), [mineru/errors.py:142-169](), [tests/unittest/test_errors.py:133-147](), [docs/next/errors.md:15-25](), [mineru/cli/commands/parse.py:50-52]()

---

# Page: mineru-kit CLI (Stateless Toolkit)

# mineru-kit CLI (Stateless Toolkit)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/api/README.md](docs/next/api/README.md)
- [docs/next/api/examples.md](docs/next/api/examples.md)
- [docs/next/api/files.md](docs/next/api/files.md)
- [docs/next/api/health-models.md](docs/next/api/health-models.md)
- [docs/next/api/responses.md](docs/next/api/responses.md)
- [docs/next/cli/mineru-kit-vlm-server.md](docs/next/cli/mineru-kit-vlm-server.md)
- [docs/next/cli/mineru-kit-webui.md](docs/next/cli/mineru-kit-webui.md)
- [docs/next/cli/mineru-kit.md](docs/next/cli/mineru-kit.md)
- [docs/next/sdk/api-parser.md](docs/next/sdk/api-parser.md)
- [mineru/cli/version_command.py](mineru/cli/version_command.py)
- [mineru/kit/commands/_base.py](mineru/kit/commands/_base.py)
- [mineru/kit/commands/api_server.py](mineru/kit/commands/api_server.py)
- [mineru/kit/commands/models.py](mineru/kit/commands/models.py)
- [mineru/kit/commands/parse.py](mineru/kit/commands/parse.py)
- [mineru/kit/commands/webui.py](mineru/kit/commands/webui.py)
- [mineru/kit/common.py](mineru/kit/common.py)
- [mineru/kit/gradio/client.py](mineru/kit/gradio/client.py)
- [mineru/kit/main.py](mineru/kit/main.py)
- [mineru/parser/api_client.py](mineru/parser/api_client.py)
- [mineru/parser/api_server.py](mineru/parser/api_server.py)
- [mineru/utils/translations.py](mineru/utils/translations.py)
- [tests/unittest/test_kit_commands.py](tests/unittest/test_kit_commands.py)
- [tests/unittest/test_kit_gradio_pdf_preview.py](tests/unittest/test_kit_gradio_pdf_preview.py)
- [tests/unittest/test_kit_zip_export.py](tests/unittest/test_kit_zip_export.py)
- [tests/unittest/test_parser_api_contract.py](tests/unittest/test_parser_api_contract.py)

</details>



## Purpose and Scope

`mineru-kit` is the stateless parsing and service toolkit of the MinerU codebase [docs/next/cli/mineru-kit.md:1-11](). Unlike the stateful `mineru` CLI—which maintains a local SQLite database (`doclib.db`), content-addressable SHA256 caches, search indices, and a daemon for agentic progressive reading—`mineru-kit` operates entirely without persistent state [docs/next/cli/mineru-kit.md:10-18]().

Its primary domains of responsibility include:
- Large-scale batch file and directory parsing (`mineru-kit parse`) [docs/next/cli/mineru-kit.md:26]().
- Model asset management (`mineru-kit models download`, `show`, `verify`) [docs/next/cli/mineru-kit.md:24]().
- Self-hosted API, single-file sync wrapper, and VLM inference server supervision (`mineru-kit api-server`, `file-parse-server`, `vlm-server`, `router`) [docs/next/cli/mineru-kit.md:28-31](), [mineru/kit/main.py:38-40]().
- Stateless WebUI hosting (`mineru-kit webui`) [docs/next/cli/mineru-kit.md:27]().
- Hardware capability and runtime diagnostics (`mineru-kit hardware`) [mineru/kit/main.py:51-53]().

Sources: [docs/next/cli/mineru-kit.md:1-18](), [mineru/kit/main.py:38-53]()

---

## Command Registration & Typer Architecture

The entrypoint for the toolkit is defined in `mineru/kit/main.py`, which instantiates a Typer application using an ordered root group [mineru/kit/main.py:26-38](). To preserve a deterministic help menu layout regardless of module import order, `OrderedRootGroup` sorts commands according to `TOP_LEVEL_COMMAND_ORDER` [mineru/kit/main.py:15-30](). Leaf commands use `RuntimeCommand` and custom context settings [mineru/kit/main.py:82-84]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
    NL_Root["Stateless CLI Toolkit Entrypoint"]
    NL_Parse["Batch File Parser Command"]
    NL_Models["Model Management Subcommand Group"]
    NL_Server["VLM Inference Server Supervision"]
    end

    subgraph CodeSpace ["Code Entity Space"]
    CLIEntry["main() in mineru/kit/main.py"] --> App["app = typer.Typer"]
    App --> RootGroup["OrderedRootGroup in mineru/kit/main.py"]
    RootGroup --> ParseCmd["parse_cmd in mineru/kit/commands/parse.py"]
    RootGroup --> ModelsApp["app in mineru/kit/commands/models.py"]
    RootGroup --> VlmServerCmd["vlm_server_cmd in mineru/kit/commands/vlm_server.py"]
    end

    NL_Root --> CLIEntry
    NL_Parse --> ParseCmd
    NL_Models --> ModelsApp
    NL_Server --> VlmServerCmd

    style CLIEntry fill:#fff,stroke:#333,stroke-width:1px
    style App fill:#fff,stroke:#333,stroke-width:1px
    style RootGroup fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 1: Bridging Natural Language to `mineru-kit` Code Entities (`mineru/kit/main.py`)*

Sources: [mineru/kit/main.py:15-85]()

---

## Subcommands Reference

### 1. `mineru-kit parse`

The `parse` command processes raw document files or entire directories into `markdown`, `middle_json`, or `zip` output bundles [docs/next/cli/mineru-kit.md:71-76](). It normalizes inputs using `expand_input_paths()` and `ensure_supported_inputs()` from `mineru/kit/common.py` [mineru/kit/common.py:28-51]().

```mermaid
sequenceDiagram
    participant User as "User / CLI"
    participant ParseCmd as "parse_cmd() in mineru/kit/commands/parse.py"
    participant KitCommon as "expand_input_paths() in mineru/kit/common.py"
    participant LocalParse as "local_parse() in mineru/parser"
    participant ApiParser as "MinerUApiParser"

    User->>ParseCmd: "mineru-kit parse inputs... -o output"
    ParseCmd->>KitCommon: "normalize_page_range_input() & expand_input_paths()"
    alt Remote Mode (--remote or --remote-url)
        ParseCmd->>ApiParser: "MinerUApiParser.parse()"
    else Local Mode
        ParseCmd->>LocalParse: "local_parse(path, tier, ocr_mode, ...)"
    end
    ParseCmd->>User: "save_parse_result() & print_success()"
```
*Figure 2: Data Flow of `mineru-kit parse` Execution*

Sources: [docs/next/cli/mineru-kit.md:71-76](), [mineru/kit/commands/parse.py:52-117](), [mineru/kit/common.py:28-51]()

---

### 2. `mineru-kit api-server`

The `api-server` subcommand exposes a FastAPI V1 REST service (`/v1/health`, `/v1/tiers`, `/v1/tasks`) for stateless parsing tasks. It accepts parameters controlling capability tiers, worker concurrency, and OCR mode without relying on a local doclib database [docs/next/cli/mineru-kit.md:28](). The command is implemented via `api_server_cmd()` in `mineru/kit/commands/api_server.py`, which configures standard streams and forwards arguments to `parser_api_server.main.main()` [mineru/kit/commands/api_server.py:13-92]().

The `api-server` also supports an optional fixed API key for authentication, VLM server URL and API key configuration, and options to disable image analysis or preload models at startup [mineru/kit/commands/api_server.py:31-33](). The `/v1/health` endpoint returns `status="ok"`, service `version`, and `features` including supported `task_output_formats` and `sources` [mineru/parser/api_server.py:182-187](). The `/v1/tiers` endpoint describes the PDF/image parsing tiers supported by the server, which can be configured via the `--tier` option [docs/next/api/health-models.md:27-44]().

Sources: [docs/next/cli/mineru-kit.md:28](), [mineru/kit/commands/api_server.py:13-98](), [mineru/parser/api_server.py:182-187](), [docs/next/api/health-models.md:27-44]()

---

### 3. `mineru-kit file-parse-server`

The `file-parse-server` subcommand launches a synchronous single-file wrapper service around the asynchronous Tasks workflow defined in `mineru/tasks` [mineru/kit/main.py:38-40](). It provides a lightweight endpoint for single-file synchronization without requiring a full multi-worker router or complex queue infrastructure.

Sources: [mineru/kit/main.py:38-40]()

---

### 4. `mineru-kit webui`

The `webui` subcommand launches a Gradio-backed document parsing interface [mineru/kit/commands/webui.py:1-129](). It verifies Gradio dependencies, configures parameters like `--api-url`, `--api-key`, `--server-name`, `--server-port`, and supports managed local API server fallback via `launch_gradio()` [mineru/kit/commands/webui.py:1-129](). The command is registered in `mineru/kit/main.py` as `webui.webui_cmd` [mineru/kit/main.py:34-36]().

The `mineru-webui` console script directly targets `mineru.kit.commands.webui:main` [tests/unittest/test_kit_commands.py:95-101](), ensuring it reuses the new kit's parameters and behavior. Boolean flags like `--preload-models` and `--disable-image-analysis` are correctly parsed as positive aliases for managed server options [tests/unittest/test_kit_commands.py:103-131]().

Sources: [mineru/kit/commands/webui.py:1-129](), [docs/next/cli/mineru-kit.md:1-100](), [mineru/kit/main.py:34-36](), [tests/unittest/test_kit_commands.py:95-131]()

---

### 5. `mineru-kit router`

The `router` subcommand coordinates multi-worker deployment by proxying V1 parse requests across multiple upstream parse servers, handling resource accounting and worker pool load distribution for multi-GPU setups [docs/next/cli/mineru-kit.md:31](). The command is registered in `mineru/kit/main.py` as `router.router_cmd` with `FORWARD_CONTEXT_SETTINGS` to allow forwarding of unknown arguments to the underlying router implementation [mineru/kit/main.py:47-49]().

Sources: [docs/next/cli/mineru-kit.md:31](), [mineru/kit/main.py:47-49]()

---

### 6. `mineru-kit vlm-server`

The `vlm-server` command launches a local VLM inference server compatible with the OpenAI Chat Completions protocol [mineru/kit/commands/vlm_server.py:1-149]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
    NL_Auto["Auto Detect VLM Engine"]
    NL_VLLM["High-Throughput vLLM GPU Server"]
    NL_MLX["Apple Silicon MLX Server"]
    end

    subgraph CodeSpace ["Code Entity Space"]
    Cmd["vlm_server_cmd() in mineru/kit/commands/vlm_server.py"] --> CheckAuto{"engine == 'auto'?"}
    CheckAuto -->|Yes| Resolve["_resolve_auto_engine() in mineru/kit/commands/vlm_server.py"]
    Resolve --> VLLModule["_module_available('vllm')"]
    Resolve --> LMModule["_module_available('lmdeploy')"]
    Resolve --> LlamaModule["_module_available('mineru_llama_cpp')"]

    Cmd -->|Explicit| Branch{"engine type"}
    Branch -->|vllm| VLLMServer["vllm_server.main()"]
    Branch -->|lmdeploy| LMServer["lmdeploy_server.main()"]
    Branch -->|llama-cpp| LlamaServer["llama_cpp_server.main()"]
    Branch -->|mlx| MLXServer["mlx_vlm_server.main()"]
    end

    NL_Auto --> Resolve
    NL_VLLM --> VLLMServer
    NL_MLX --> MLXServer

    style Cmd fill:#fff,stroke:#333,stroke-width:1px
    style Resolve fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 3: VLM Server Engine Resolution and Dispatch Architecture*

The `mineru-openai-server` console script is an alias for `mineru-kit vlm-server`, directly reusing its parameters and behavior [docs/next/cli/mineru-kit.md:39-40](), [tests/unittest/test_kit_commands.py:150-161]().

Sources: [mineru/kit/commands/vlm_server.py:1-149](), [docs/next/cli/mineru-kit.md:39-40](), [tests/unittest/test_kit_commands.py:150-161]()

---

### 7. `mineru-kit hardware`

The `hardware` command group (implemented in `mineru/kit/commands/hardware.py`) detects recommended capability tiers, probes hardware runtimes (Torch, ONNX Runtime, llama.cpp, vLLM, LMDeploy, MLX), and renders structured diagnostic summaries without modifying local state [mineru/kit/commands/hardware.py:1-318]().

Sources: [mineru/kit/commands/hardware.py:1-318]()

---

### 8. `mineru-kit models`

The `models` command group manages local model weights, verifying path integrity and downloading necessary assets from HuggingFace or ModelScope [mineru/kit/commands/models.py:31-171]().

| Subcommand | Description | Key Options |
|---|---|---|
| `mineru-kit models download` | Downloads a specific model repository or all repositories required by a given tier [mineru/kit/commands/models.py:86-90]() | `--tier`, `--small-backend`, `--vlm-engine`, `--source`, `--verbose` [mineru/kit/commands/models.py:91-105]() |
| `mineru-kit models show` | Inspects configuration sources, active backend resolution, and disk readiness [mineru/kit/commands/models.py:123-135]() | `--small-backend`, `--vlm-engine` [mineru/kit/commands/models.py:125-134]() |
| `mineru-kit models verify` | Validates completion markers and critical paths for local weights [mineru/kit/commands/models.py:1-228]() | `--tier`, `--small-backend`, `--vlm-engine` [mineru/kit/commands/models.py:1-228]() |

The `mineru-models-download` console script is an alias for `mineru-kit models download`, allowing direct invocation without the `models` subcommand [docs/next/cli/mineru-kit.md:41](), [tests/unittest/test_kit_commands.py:150-161](). The `_validate_download_source()` helper ensures that the `--source` option specifies a supported model source [mineru/kit/commands/models.py:35-47](). The `_select_target_repos()` function determines which model repositories to download based on the provided parameters [mineru/kit/commands/models.py:50-77]().

Sources: [mineru/kit/commands/models.py:1-171](), [docs/next/cli/mineru-kit.md:1-100](), [docs/next/cli/mineru-kit.md:41](), [tests/unittest/test_kit_commands.py:150-161]()

---

## Shared Kit Helpers & i18n

`mineru-kit` relies on shared helper modules under `mineru/kit/common.py` and internationalization utilities under `mineru/utils/i18n.py` [mineru/kit/common.py:1-140](), [mineru/utils/i18n.py:1-50]().

- **Path Expansion & Validation**: `expand_input_paths()` resolves file and directory inputs, while `ensure_supported_inputs()` verifies extension validity against `PARSEABLE_EXTENSIONS` [mineru/kit/common.py:28-51](). `resolve_batch_output_paths()` ensures collision-free destination mapping for batch jobs [mineru/kit/common.py:67-95]().
- **Result Persistence**: `save_parse_result()` serializes `ParseResult` objects into `markdown`, `middle_json`, or zipped asset bundles (`zip`), managing temporary extraction directories securely [mineru/kit/common.py:108-128]().
- **Localization**: User-visible CLI help strings, prompts, and status messages are wrapped with `t()` from `mineru.utils.i18n`, supporting POSIX environment precedence [mineru/kit/common.py:14-14](), [mineru/utils/i18n.py:1-50](). Protocol strings and error codes remain untranslated.

Sources: [mineru/kit/common.py:1-140](), [mineru/utils/i18n.py:1-50]()

---

# Page: V1 REST API Server

# V1 REST API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/usage/http_api.md](docs/en/usage/http_api.md)
- [docs/next/api/README.md](docs/next/api/README.md)
- [docs/next/api/examples.md](docs/next/api/examples.md)
- [docs/next/api/files.md](docs/next/api/files.md)
- [docs/next/api/health-models.md](docs/next/api/health-models.md)
- [docs/next/api/responses.md](docs/next/api/responses.md)
- [docs/next/cli/mineru-kit.md](docs/next/cli/mineru-kit.md)
- [docs/next/sdk/api-parser.md](docs/next/sdk/api-parser.md)
- [docs/zh/usage/http_api.md](docs/zh/usage/http_api.md)
- [mineru/kit/commands/api_server.py](mineru/kit/commands/api_server.py)
- [mineru/kit/commands/parse.py](mineru/kit/commands/parse.py)
- [mineru/kit/main.py](mineru/kit/main.py)
- [mineru/parser/api_client.py](mineru/parser/api_client.py)
- [mineru/parser/api_server.py](mineru/parser/api_server.py)
- [tests/unittest/test_api_offline_docs.py](tests/unittest/test_api_offline_docs.py)
- [tests/unittest/test_kit_commands.py](tests/unittest/test_kit_commands.py)
- [tests/unittest/test_parser_api_contract.py](tests/unittest/test_parser_api_contract.py)

</details>



## Purpose and Scope
This page details the implementation of the MinerU V1 REST API Server (`mineru/parser/api_server.py`) [mineru/parser/api_server.py:1-43](), which provides an OpenAI-compatible and Tasks-based HTTP interface for document parsing, uploads lifecycle management, asynchronous parse job execution, artifact retrieval, and capability discovery. It covers the FastAPI application lifecycle, request routing, `FileStore` [mineru/parser/api_server.py:28-28]() and task store internals, source handling, tier enforcement, and structured error handling.

Sources: [mineru/parser/api_server.py:1-43](), [mineru/kit/commands/api_server.py:13-73]()

---

## 1. Architecture & Entrypoints

The V1 REST API Server is implemented using FastAPI and can be initialized programmatically via `create_app()` [mineru/parser/api_server.py:30-30]() or through the command-line interface via `mineru-kit api-server` [mineru/kit/commands/api_server.py:13-97](). The `mineru-kit api-server` command [mineru/kit/commands/api_server.py:13-97]() acts as a wrapper, forwarding arguments to the `parser_api_server.main.main()` function [mineru/kit/commands/api_server.py:68-91]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLIEntryPoint["CLI Entrypoint"] --> APICommand["API Server Command"]
        FastAPIApp["FastAPI Application"] --> LifespanStartup["Lifespan Startup"]
    end

    subgraph "Code Entity Space"
        mineru_kit_api_server_py["mineru/kit/commands/api_server.py"] --> api_server_cmd["api_server_cmd()"]
        api_server_cmd --> parser_api_server_main_main["parser_api_server.main.main()"]
        parser_api_server_main_main --> create_app_func["create_app()"]
        create_app_func --> FastAPI_App_Instance["FastAPI_App_Instance"]
        FastAPI_App_Instance --> ensure_tier_runtime_dependencies_func["ensure_tier_runtime_dependencies()"]
    end
```
Sources: [mineru/kit/commands/api_server.py:13-108](), [mineru/parser/api_server.py:30-45](), [mineru/parser/api_server.py:77-79]()

---

## 2. Core Endpoints & Capability Discovery

The API server exposes discovery and health endpoints that allow clients and orchestrators (such as the document library and Gradio UI) to inspect available capabilities before submitting parsing workloads.

- **`GET /v1/health`**: Returns server operational status, version, and supported peripheral features (e.g., `webhook`, allowed `task_output_formats`, and `sources`) [docs/next/api/health-models.md:8-14](). The response is structured by the `HealthResponse` Pydantic model [mineru/parser/api_server.py:188-193]().
- **`GET /v1/tiers`**: Lists active quality tiers (`flash`, `basic`, `standard`, `advanced`) and their mapped `current_model` identifiers [docs/next/api/health-models.md:26-35](). The available tiers are determined by the server's configuration (e.g., `--tier` argument) [docs/next/api/health-models.md:36-43]().
- **`GET /v1/models` & `/v1/models/{model}`**: Provides an OpenAI-compatible model registry listing MinerU logical models and metadata [docs/next/api/health-models.md:17-25]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        HealthCheckEndpoint["Health Check Endpoint"] --> TierDiscoveryEndpoint["Tier Discovery Endpoint"]
        ModelRegistryEndpoint["Model Registry Endpoint"] --> ResponseObjects["Response Objects"]
    end

    subgraph "Code Entity Space"
        Client["Client"] --> GetHealth["GET /v1/health"]
        Client --> GetTiers["GET /v1/tiers"]
        Client --> GetModels["GET /v1/models"]
        GetHealth --> HealthResponseModel["HealthResponse (mineru.parser.api_server.HealthResponse)"]
        GetTiers --> resolve_server_tiers_func["resolve_server_tiers()"]
        resolve_server_tiers_func --> TiersResponse["List of Tier objects"]
        GetModels --> ModelRegistry["ModelRegistry (mineru.model.registry)"]
    end
```
Sources: [docs/next/api/health-models.md:8-47](), [mineru/parser/api_server.py:31-36](), [mineru/parser/api_server.py:181-193](), [mineru/parser/api_server.py:74-74]()

---

## 3. Uploads Lifecycle & Task Manifest Workflow

The server manages uploaded source documents and generated parsing artifacts via file storage abstractions and the `/v1/tasks` manifest workflow (`build_task_router` [mineru/parser/api_server.py:84-84]()). The `FileStore` class [mineru/parser/api_server.py:28-28]() handles the temporary storage and retrieval of files.

1. **`POST /v1/tasks`**: Submits a JSON manifest containing a `files` array with metadata (file name, size, SHA-256 sum, and page range). The server responds with task creation info and upload targets for any files not already present in the content store [docs/next/api/README.md:53-53]().
2. **`PUT` Uploads**: Clients upload file binaries directly to the provided upload links or endpoints [docs/next/api/README.md:56-56](). These uploads are handled by the `FileStore` [mineru/parser/api_server.py:28-28]() which manages temporary file storage and retention.
3. **Task Execution**: Once files are available, background workers pick up the task and execute the document parsing pipeline via `parse_async` [mineru/parser/api_server.py:61-61]().

Sources: [mineru/parser/api_server.py:81-86](), [docs/next/api/README.md:43-60](), [mineru/parser/api_server.py:28-28]()

---

## 4. Parse Jobs, Source Handling & Cancellation

Document parsing is coordinated asynchronously through the tasks router (`build_task_router` [mineru/parser/api_server.py:84-84]()), which handles multiple input sources. The `TaskExecution` class [mineru/parser/api_server.py:83-83]() encapsulates the state and logic for a single parsing job.

### Source Handling & Resolution
The API handles source resolution through explicit validation of file identity, size, and checksums [docs/next/api/responses.md:97-107]():
- `file_id`: References an already uploaded file managed by the server store.
- `url`: Downloads a remote file via HTTP/HTTPS with configured timeouts and security policies. The `_MAX_URL_BYTES_DEFAULT` [mineru/parser/api_server.py:87-87]() constant defines the maximum allowed size for URL downloads.
- `inline`: Decodes base64 payload data.
- `local`: Direct filesystem path access (supported in specific self-hosted modes).

```mermaid
graph TD
    subgraph "Job Submission Space"
        ClientJob["Client"] --> PostTasks["POST /v1/tasks"]
        PostTasks --> TaskStoreService["TaskStore (mineru.tasks.service.TaskStore)"]
    end

    subgraph "Execution Engine"
        TaskStoreService --> TaskExecutionManager["TaskExecution (mineru.tasks.execution.TaskExecution)"]
        TaskExecutionManager --> ParseAsyncFunc["parse_async() (mineru.parser.parse_async)"]
        ParseAsyncFunc --> FileStoreComponent["FileStore (mineru.parser.api_server.FileStore)"]
    end
```
Sources: [mineru/parser/api_server.py:81-86](), [mineru/parser/api_client.py:121-186](), [mineru/parser/api_server.py:87-87]()

### Job & Task Lifecycle States
Tasks transition through standard lifecycle statuses (`TaskStatus` [mineru/parser/api_client.py:37-37]()):
- `waiting-file`: Awaiting file uploads.
- `pending`: Queued for execution.
- `running`: Actively parsing files.
- `completed`: Successfully finished.
- `partial`: Completed with partial file errors.
- `failed`: Execution failed.
- `canceled`: Terminated via `POST /v1/tasks/{task_id}/cancel`.

Sources: [mineru/parser/api_server.py:80-86](), [mineru/parser/api_client.py:37-67]()

---

## 5. File Content Download & Usage

Once a task reaches a terminal state (`completed` or `partial`), output artifact files can be retrieved. The `FileStore` [mineru/parser/api_server.py:28-28]() is responsible for managing these output files.

- **`GET /v1/files/{file_id}/content`**: Streams the binary or text content of a requested output artifact (ZIP archives, Markdown, JSON, etc.) [docs/next/api/README.md:51-51](). This is handled by the `FileStore.get_file_path()` method [mineru/parser/api_server.py:1000-1000]() which returns the path to the stored file.
- **`GET /v1/usage`**: Returns usage metrics and limits associated with the active API session or key [docs/next/api/README.md:57-57]().

Sources: [mineru/parser/api_server.py:31-36](), [docs/next/api/README.md:43-60](), [mineru/parser/api_server.py:28-28]()

---

## 6. Tier Enforcement, Capabilities & Error Codes

The API server strictly enforces tier capabilities advertised by `/v1/tiers` [docs/next/api/health-models.md:26-47](). If a client requests an unsupported tier, the server rejects the request with structured error responses [docs/next/api/responses.md:52-73](). Tier enforcement is managed by `resolve_server_tiers` [mineru/parser/api_server.py:74-74]() and `ensure_tier_runtime_dependencies` [mineru/parser/api_server.py:77-79]().

### Error Envelope Structure
Errors returned by the API adhere to an OpenAI-compatible JSON schema managed by `ErrorResponse` and `ErrorDetail` [mineru/parser/api_server.py:81-86](): The `_error_response` function [mineru/parser/api_server.py:123-128]() constructs these JSON responses.

```json
{
  "error": {
    "code": "quality_tier_unavailable",
    "message": "The requested quality tier is disabled on this server instance.",
    "param": "tier"
  }
}
```

### Common Error Codes
| HTTP Status | Code | Description |
| :--- | :--- | :--- |
| `400` | `invalid_request` | Malformed request or invalid parameters |
| `400` | `file_hash_mismatch` | Uploaded file hash does not match manifest |
| `401` | `invalid_api_key` | Missing or invalid API bearer token |
| `403` | `quota_exceeded` | Account or deployment quota exceeded |
| `404` | `task_not_found` | Requested task ID does not exist |
| `409` | `task_already_terminal` | Cannot cancel or modify a finished task |
| `503` | `quality_tier_unavailable` | Requested tier is disabled or lacks dependencies |

Sources: [mineru/parser/api_server.py:81-86](), [docs/next/api/responses.md:97-122](), [mineru/parser/api_server.py:123-128]()

---

# Page: Router & Multi-Worker Deployment

# Router & Multi-Worker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mineru/kit/router/app.py](mineru/kit/router/app.py)
- [mineru/kit/router/cli.py](mineru/kit/router/cli.py)
- [mineru/kit/router/proxy.py](mineru/kit/router/proxy.py)
- [mineru/kit/router/resources.py](mineru/kit/router/resources.py)
- [mineru/kit/router/route_state.py](mineru/kit/router/route_state.py)
- [mineru/kit/router/tasks.py](mineru/kit/router/tasks.py)
- [mineru/kit/router/workers.py](mineru/kit/router/workers.py)
- [scripts/http_task_example.py](scripts/http_task_example.py)
- [tests/unittest/task_test_utils.py](tests/unittest/task_test_utils.py)
- [tests/unittest/test_engine_dead_lifecycle.py](tests/unittest/test_engine_dead_lifecycle.py)
- [tests/unittest/test_resource_retention.py](tests/unittest/test_resource_retention.py)
- [tests/unittest/test_router_balancing.py](tests/unittest/test_router_balancing.py)
- [tests/unittest/test_router_cascade.py](tests/unittest/test_router_cascade.py)
- [tests/unittest/test_router_route_state.py](tests/unittest/test_router_route_state.py)
- [tests/unittest/test_task_api.py](tests/unittest/test_task_api.py)
- [tests/unittest/test_task_file_states.py](tests/unittest/test_task_file_states.py)
- [tests/unittest/test_task_http.py](tests/unittest/test_task_http.py)
- [tests/unittest/test_v1_router.py](tests/unittest/test_v1_router.py)

</details>



The purpose of this document is to detail the architecture, implementation, and request lifecycle of the `mineru-kit` router (`mineru/kit/router/app.py`). The router acts as an independent FastAPI proxy, worker pool manager, resource accounting layer, and task reconciliation engine [mineru/kit/router/app.py:2](). It distributes MinerU V1 document parsing and task requests across multiple upstream parse servers or multi-GPU local processes, manages caller authorization scopes, tracks resource lifecycles, and proxies requests with generation safety [mineru/kit/router/app.py:43](), [mineru/kit/router/resources.py:2](), [mineru/kit/router/proxy.py:2]().

Sources: [mineru/kit/router/app.py:2](), [mineru/kit/router/app.py:43](), [mineru/kit/router/resources.py:2](), [mineru/kit/router/proxy.py:2]()

---

## 1. Worker Pool & Resource Discovery

The router manages a pool of upstream V1 API workers via `WorkerPool` and `RouterSettings` [mineru/kit/router/workers.py:156-179](). Workers can be external pre-existing base URLs or managed local subprocesses executing `mineru-kit api-server` instances bound to individual hardware accelerators [mineru/kit/router/workers.py:179]().

- **`RouterSettings`**: Holds configuration properties such as `upstream_urls`, `local_gpus`, `worker_host`, `worker_tier`, `worker_concurrency`, `preload_models`, and `retention_seconds` [mineru/kit/router/workers.py:156-169]().
- **`parse_local_gpus()`**: Interprets the `--local-gpus` argument (`auto`, `none`, or a device ID CSV list) [mineru/kit/router/workers.py:116-141](). When set to `auto`, it queries the runtime device via `get_device()` and counts visible devices via `accelerator_device_count()` [mineru/kit/router/workers.py:88-102]().
- **`reserve_local_port()`**: Binds a temporary TCP socket on `worker_host` to allocate conflict-free local ports for supervised workers [mineru/kit/router/workers.py:105-114]().
- **`ManagedLocalWorker`**: Spawns and supervises local FastAPI parse servers using `ManagedProcessControl`, configuring environment variables such as `CUDA_VISIBLE_DEVICES` or vendor equivalents [mineru/kit/router/workers.py:23](), [mineru/kit/router/workers.py:179]().

### Diagram: Worker Discovery and Local Spawning
```mermaid
graph TD
    RouterCLI["router_cmd"] --> RouterSettings["RouterSettings"]
    RouterSettings --> ParseLocalGpus["parse_local_gpus"]
    ParseLocalGpus -->|"auto or CSV"| ReservePort["reserve_local_port"]
    ReservePort --> ManagedWorker["ManagedLocalWorker"]
    ManagedWorker -->|"subprocess"| ApiServer["mineru-kit-api-server"]

    subgraph Code_Entity_Space ["Code Entity Space"]
        RouterSettings["mineru/kit/router/workers.py::RouterSettings"]
        ParseLocalGpus["mineru/kit/router/workers.py::parse_local_gpus"]
        ReservePort["mineru/kit/router/workers.py::reserve_local_port"]
        ManagedWorker["mineru/kit/router/workers.py::ManagedLocalWorker"]
    end
```
Sources: [mineru/kit/router/workers.py:88-176]()

---

## 2. Resource Accounting, Registry & Retention

Because incoming requests can be distributed across different upstream workers, the router maintains independent public resource identifiers (`file-`, `job_`) mapped to backend-specific identifiers [mineru/kit/router/resources.py:22-27]().

- **`ResourceRegistry`**: Tracks active `file` and `job` entries in memory, isolating resources by caller authorization scope derived from the request header via `_caller_scope()` [mineru/kit/router/app.py:46-51](), [mineru/kit/router/resources.py:35-76]().
- **`SourceFileStore`**: Manages a temporary directory (`mineru-v1-router-sources-`) to cache uploaded source bytes [mineru/kit/router/resources.py:88-99](). When a job targets an upstream worker different from where the file was uploaded, `SourceFileStore` supplies byte streams to replicate the file to the target worker [mineru/kit/router/app.py:43](), [mineru/kit/router/resources.py:105-144]().
- **Retention Management**: Relies on `resolve_retention_seconds()` to handle terminal resource cleanup deadlines [mineru/kit/router/resources.py:19]().

### Table: Router Resource Types & Public Prefixes
| Resource Kind | Public ID Prefix | Storage / Registry Class | Purpose |
| :--- | :--- | :--- | :--- |
| `file` | `file-` | `SourceFileStore` / `ResourceRegistry` | Completed file records associated with source binaries or parse outputs |
| `job` | `job_` | `ResourceRegistry` | Asynchronous document parsing task tracking across workers |

Sources: [mineru/kit/router/app.py:43-51](), [mineru/kit/router/resources.py:22-76](), [mineru/kit/router/resources.py:88-144]()

---

## 3. Proxying, Tasks & V1 Request Routing

The router intercepts incoming FastAPI requests and proxies them to the selected worker using `httpx` [mineru/kit/router/proxy.py:2](), [mineru/kit/router/proxy.py:77-119]().

- **Header Forwarding**: `forwarded_headers()` strips hop-by-hop headers while preserving client authentication tokens [mineru/kit/router/proxy.py:20-33](), [mineru/kit/router/proxy.py:61-70]().
- **Streaming & Proxying**: `request_upstream()` and `stream_upstream()` handle regular and streaming HTTP requests, wrapping responses with `_UpstreamStreamingResponse` to ensure proper resource cleanup [mineru/kit/router/proxy.py:77-179]().
- **Task Adapters**: `mineru/kit/router/tasks.py` provides single-file task adapters (`read_task_execution()`, `_worker_request()`) allowing the router to reconcile task execution states across worker boundaries [mineru/kit/router/tasks.py:1-170]().
- **Job Reconciliation Loop**: `_job_reconcile_loop()` runs in the background to poll worker tasks, ensuring execution loads are returned even if HTTP clients disconnect [mineru/kit/router/app.py:124-165]().

### Diagram: V1 Request Proxying & Task Routing
```mermaid
graph TD
    Client["V1 Client"] -- "POST /v1/tasks" --> FastAPIApp["create_app"]
    FastAPIApp --> SelectWorker["WorkerPool.select"]
    SelectWorker --> ReqUpstream["request_upstream"]
    ReqUpstream --> TargetWorker["Upstream mineru-api"]
    TargetWorker --> TaskAdapter["read_task_execution"]
    TaskAdapter --> Client

    subgraph Code_Entity_Space ["Code Entity Space"]
        FastAPIApp["mineru/kit/router/app.py::create_app"]
        SelectWorker["mineru/kit/router/workers.py::WorkerPool.select"]
        ReqUpstream["mineru/kit/router/proxy.py::request_upstream"]
        TaskAdapter["mineru/kit/router/tasks.py::read_task_execution"]
    end
```
Sources: [mineru/kit/router/app.py:124-172](), [mineru/kit/router/proxy.py:77-119](), [mineru/kit/router/tasks.py:134-170]()

---

## 4. Route State & Leases

To track execution lifecycles without polluting upstream HTTP response caches, the router uses specialized state classes [mineru/kit/router/route_state.py:1-44]().

- **`ExecutionRouteState`**: Encapsulates single-file execution snapshots (`TaskExecution`), upstream file IDs, job reservations, and upstream error flags [mineru/kit/router/route_state.py:26-36]().
- **`ResultLease`**: Records parent task result leases, wall-clock expiration times, and monotonic refresh timestamps [mineru/kit/router/route_state.py:15-22]().
- **Generation Safety**: `JobReservation` tracks worker generation values via `release_reservation()`. This ensures that delayed releases from older generations do not corrupt active slot counts on newly recycled or restarted worker generations [mineru/kit/router/route_state.py:37-42]().

### Diagram: Execution Route State and Lease Management
```mermaid
graph TD
    ExecutionRoute["ExecutionRoute"] --> ExecutionRouteState["ExecutionRouteState"]
    ExecutionRouteState --> TaskExecution["TaskExecution"]
    ExecutionRouteState --> JobReservation["JobReservation"]
    ExecutionRoute --> ResultLease["ResultLease"]

    subgraph Code_Entity_Space ["Code Entity Space"]
        ExecutionRoute["mineru/kit/router/resources.py::ExecutionRoute"]
        ExecutionRouteState["mineru/kit/router/route_state.py::ExecutionRouteState"]
        TaskExecution["mineru/tasks/execution.py::TaskExecution"]
        JobReservation["mineru/kit/router/workers.py::JobReservation"]
        ResultLease["mineru/kit/router/route_state.py::ResultLease"]
    end
```
Sources: [mineru/kit/router/route_state.py:1-44]()

---

## 5. CLI, Admin API & Service Interfaces

The router is exposed to users via the `mineru-kit router` CLI command, implemented by `router_cmd()` [mineru/kit/router/cli.py:20-49]().

- **CLI Parameters**: Supports options such as `--host`, `--port`, `--reload`, `--upstream-url` (repeatable), `--local-gpus`, `--worker-host`, `--worker-tier`, `--worker-concurrency`, `--retention-seconds`, `--preload-models`, and `--admin-api-key` [mineru/kit/router/cli.py:20-48]().
- **Admin API Router**: Integrated via `build_admin_router()` in `mineru/kit/router/app.py`, providing management and administrative endpoints over the router state [mineru/kit/router/app.py:43]().
- **Server Startup**: Configures environment variables via `RouterSettings` and launches the FastAPI application via `uvicorn.run()` [mineru/kit/router/cli.py:74-84]().

Sources: [mineru/kit/router/app.py:43](), [mineru/kit/router/cli.py:20-84]()

---

# Page: Gradio WebUI

# Gradio WebUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mineru/backend/analysis/mhtml.py](mineru/backend/analysis/mhtml.py)
- [mineru/kit/gradio/__init__.py](mineru/kit/gradio/__init__.py)
- [mineru/kit/gradio/app.py](mineru/kit/gradio/app.py)
- [mineru/kit/gradio/artifacts.py](mineru/kit/gradio/artifacts.py)
- [mineru/kit/gradio/conversion.py](mineru/kit/gradio/conversion.py)
- [mineru/kit/gradio/conversion_service.py](mineru/kit/gradio/conversion_service.py)
- [mineru/kit/gradio/document_io.py](mineru/kit/gradio/document_io.py)
- [mineru/kit/gradio/i18n.py](mineru/kit/gradio/i18n.py)
- [mineru/kit/gradio/mhtml_preview.py](mineru/kit/gradio/mhtml_preview.py)
- [mineru/kit/gradio/source_preview.py](mineru/kit/gradio/source_preview.py)
- [mineru/kit/gradio/sources.py](mineru/kit/gradio/sources.py)
- [mineru/kit/gradio/status.py](mineru/kit/gradio/status.py)
- [mineru/resources/gradio_app.css](mineru/resources/gradio_app.css)
- [mineru/resources/gradio_app.js](mineru/resources/gradio_app.js)
- [mineru/resources/gradio_conversion.js](mineru/resources/gradio_conversion.js)
- [mineru/resources/gradio_download.js](mineru/resources/gradio_download.js)
- [mineru/resources/gradio_header.html](mineru/resources/gradio_header.html)
- [mineru/resources/gradio_header.js](mineru/resources/gradio_header.js)
- [mineru/resources/gradio_i18n.js](mineru/resources/gradio_i18n.js)
- [mineru/resources/gradio_outline.css](mineru/resources/gradio_outline.css)
- [mineru/resources/gradio_outline.js](mineru/resources/gradio_outline.js)
- [mineru/resources/gradio_page_control.html](mineru/resources/gradio_page_control.html)
- [mineru/resources/gradio_page_range.js](mineru/resources/gradio_page_range.js)
- [mineru/resources/gradio_pdf_preview.js](mineru/resources/gradio_pdf_preview.js)
- [mineru/resources/gradio_source_preview.js](mineru/resources/gradio_source_preview.js)
- [mineru/resources/gradio_status_timer.js](mineru/resources/gradio_status_timer.js)
- [mineru/resources/gradio_tier.css](mineru/resources/gradio_tier.css)
- [mineru/resources/gradio_tier.html](mineru/resources/gradio_tier.html)
- [mineru/resources/gradio_tier.js](mineru/resources/gradio_tier.js)
- [mineru/resources/gradio_trace.js](mineru/resources/gradio_trace.js)
- [mineru/resources/gradio_trace_html.js](mineru/resources/gradio_trace_html.js)
- [mineru/resources/gradio_upload.LICENSE](mineru/resources/gradio_upload.LICENSE)
- [mineru/resources/gradio_upload.html](mineru/resources/gradio_upload.html)
- [mineru/resources/gradio_upload.js](mineru/resources/gradio_upload.js)
- [mineru/resources/pdf_preview/trace.mjs](mineru/resources/pdf_preview/trace.mjs)
- [mineru/resources/pdf_preview/viewer.css](mineru/resources/pdf_preview/viewer.css)
- [mineru/resources/pdf_preview/viewer.mjs](mineru/resources/pdf_preview/viewer.mjs)
- [tests/browser/gradio_merge_checks.js](tests/browser/gradio_merge_checks.js)
- [tests/browser/gradio_outline_checks.js](tests/browser/gradio_outline_checks.js)
- [tests/unittest/test_kit_gradio.py](tests/unittest/test_kit_gradio.py)
- [tests/unittest/test_kit_gradio_conversion.cjs](tests/unittest/test_kit_gradio_conversion.cjs)
- [tests/unittest/test_kit_gradio_conversion.py](tests/unittest/test_kit_gradio_conversion.py)
- [tests/unittest/test_kit_gradio_document_io.py](tests/unittest/test_kit_gradio_document_io.py)
- [tests/unittest/test_kit_gradio_download.cjs](tests/unittest/test_kit_gradio_download.cjs)
- [tests/unittest/test_kit_gradio_download.py](tests/unittest/test_kit_gradio_download.py)
- [tests/unittest/test_kit_gradio_html.py](tests/unittest/test_kit_gradio_html.py)
- [tests/unittest/test_kit_gradio_i18n.cjs](tests/unittest/test_kit_gradio_i18n.cjs)
- [tests/unittest/test_kit_gradio_i18n.py](tests/unittest/test_kit_gradio_i18n.py)
- [tests/unittest/test_kit_gradio_image_names.py](tests/unittest/test_kit_gradio_image_names.py)
- [tests/unittest/test_kit_gradio_mhtml_preview.py](tests/unittest/test_kit_gradio_mhtml_preview.py)
- [tests/unittest/test_kit_gradio_office_preview.py](tests/unittest/test_kit_gradio_office_preview.py)
- [tests/unittest/test_kit_gradio_outline.py](tests/unittest/test_kit_gradio_outline.py)
- [tests/unittest/test_kit_gradio_page_range.cjs](tests/unittest/test_kit_gradio_page_range.cjs)
- [tests/unittest/test_kit_gradio_page_range.py](tests/unittest/test_kit_gradio_page_range.py)
- [tests/unittest/test_kit_gradio_pdf_preview.cjs](tests/unittest/test_kit_gradio_pdf_preview.cjs)
- [tests/unittest/test_kit_gradio_source_preview.cjs](tests/unittest/test_kit_gradio_source_preview.cjs)
- [tests/unittest/test_kit_gradio_source_preview.py](tests/unittest/test_kit_gradio_source_preview.py)
- [tests/unittest/test_kit_gradio_sources.py](tests/unittest/test_kit_gradio_sources.py)
- [tests/unittest/test_kit_gradio_status.py](tests/unittest/test_kit_gradio_status.py)
- [tests/unittest/test_kit_gradio_status_timer.cjs](tests/unittest/test_kit_gradio_status_timer.cjs)
- [tests/unittest/test_kit_gradio_tier.cjs](tests/unittest/test_kit_gradio_tier.cjs)
- [tests/unittest/test_kit_gradio_trace.cjs](tests/unittest/test_kit_gradio_trace.cjs)
- [tests/unittest/test_kit_gradio_trace.py](tests/unittest/test_kit_gradio_trace.py)
- [tests/unittest/test_kit_gradio_upload.cjs](tests/unittest/test_kit_gradio_upload.cjs)
- [tests/unittest/test_kit_gradio_upload.py](tests/unittest/test_kit_gradio_upload.py)
- [tests/unittest/test_parse_result_assets.py](tests/unittest/test_parse_result_assets.py)
- [tests/unittest/test_pdf_page_id.py](tests/unittest/test_pdf_page_id.py)

</details>



## Purpose & Scope

This page documents the technical design, component architecture, and runtime behavior of the MinerU Gradio WebUI subsystem (`mineru-kit webui`) [mineru/kit/commands/webui.py:1-40](). Built on top of Gradio (`gradio>=6.8,<7`) [mineru/kit/commands/webui.py:19-30](), the WebUI serves as a rich, interactive document parsing interface that communicates exclusively with the MinerU V1 REST API server. It provides capability-driven tier selection, dual-slider page range controls, native PDF.js and OFD source document previews, real-time status streaming, and multi-format ZIP downloads [mineru/kit/gradio/app.py:28-51]().

Sources: [mineru/kit/commands/webui.py:1-129](), [mineru/kit/gradio/app.py:1-51]()

---

## 1. Application Initialization & Launch Architecture

The entrypoint for the web interface is the `webui` Typer command [tests/unittest/test_kit_gradio.py:27](), which validates runtime requirements—such as checking that `gradio` is installed within the compatible version range [mineru/kit/commands/webui.py:19-30]()—and forwards arguments to `launch_gradio()` [tests/unittest/test_kit_gradio_page_range.py:44-48]() or `build_gradio_app()` [tests/unittest/test_kit_gradio.py:34]().

If an external API base URL (`--api-url`) is omitted, the launcher instantiates a `ManagedLocalApiServer` subprocess [tests/unittest/test_kit_gradio_page_range.py:104-150]() running `mineru-kit api-server`. Before building the Gradio UI via `build_gradio_app()`, the system performs server capability discovery via `V1ArtifactClient.discover()` to inspect supported tiers (`/v1/tiers`) and health (`/v1/health`) [tests/unittest/test_kit_gradio_page_range.py:72-73]().

```mermaid
graph TD
    A["webui_command"] --> B{"api_url provided?"}
    B -- "No" --> C["ManagedLocalApiServer.start"]
    B -- "Yes" --> D["V1ArtifactClient.discover"]
    C --> D
    D --> E{"Flash tier supported?"}
    E -- "No" --> F["Spawn local Flash loopback server"]
    E --> G["build_gradio_app"]
    F --> G
    G --> H["demo.launch"]
```
*Figure 1.1: WebUI Initialization and Capability Discovery Flow.*

Sources: [mineru/kit/commands/webui.py:62-120](), [mineru/kit/gradio/app.py:80-140](), [tests/unittest/test_kit_gradio_page_range.py:70-167]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_LAUNCH["Launch WebUI Command"]
        NL_SERVER["Managed Local API Server"]
        NL_CLIENT["Artifact REST Client"]
        NL_BUILD["Gradio App Builder"]
    end
    subgraph "Code Entity Space"
        CE_CMD["mineru.kit.commands.webui.webui"]
        CE_SERVER["mineru.kit.gradio.client.ManagedLocalApiServer"]
        CE_CLIENT["mineru.kit.gradio.client.V1ArtifactClient"]
        CE_BUILD["mineru.kit.gradio.app.build_gradio_app"]
    end
    NL_LAUNCH --> CE_CMD
    NL_SERVER --> CE_SERVER
    NL_CLIENT --> CE_CLIENT
    NL_BUILD --> CE_BUILD
```
*Figure 1.2: Bridging Natural Language Initialization to Code Entities.*

Sources: [mineru/kit/commands/webui.py:1-129](), [mineru/kit/gradio/client.py:1-150](), [mineru/kit/gradio/app.py:1-51]()

Sources: [mineru/kit/commands/webui.py:1-129](), [mineru/kit/gradio/app.py:1-51]()

---

## 2. Client & Server Management

The communication layer between the WebUI and the parsing backend is split into robust client abstractions defined in `mineru/kit/gradio/client.py`:

*   **`V1ArtifactClient`**: Handles asynchronous HTTP requests to the V1 REST endpoints (`/v1/health`, `/v1/tiers`, `/v1/parse/jobs`, file uploads) using an `httpx.AsyncClient` wrapper [tests/unittest/test_kit_gradio.py:129-171](). It manages bearer tokens (`api_key`), multipart file uploads, job submission, status polling, and result downloading.
*   **`ManagedLocalApiServer`**: Manages the lifecycle of a locally spawned `mineru-kit api-server` subprocess. It allocates ports, passes concurrency and preload configurations [tests/unittest/test_kit_gradio_page_range.py:141-147](), monitors process health, and cleanly terminates the server and cleans up temporary directories upon exit.
*   **`V1ServerCapabilities`**: A data container holding discovered server capabilities, such as available parse tiers (`flash`, `basic`, `standard`, `advanced`), supported compression/archive formats, and file reference styles (`file_id` vs payload) [tests/unittest/test_kit_gradio_page_range.py:72]().

Sources: [mineru/kit/gradio/client.py:1-150](), [tests/unittest/test_kit_gradio_page_range.py:100-150]()

---

## 3. UI Controls: Tier Selection & Page Range Management

### Tier Selection
The tier control uses an interactive slider mapped to the discrete tiers: `flash` (index 0), `basic` (index 1), `standard` (index 2), and `advanced` (index 3). When file types that require flash-only parsing—such as CSV, EPUB, OFD, HTML, or Office documents (`FLASH_ONLY_PARSE_EXTENSIONS`)—are uploaded, the tier selection automatically locks to `flash` and grays out the slider [tests/unittest/test_kit_gradio_page_range.cjs:60-82](). The UI remembers the user's previously selected non-locked tier so that switching back to PDF or image files restores their preference.

### Page Range Management
For multi-page PDFs under non-flash tiers, a dual-handle page range slider is rendered [mineru/resources/gradio_app.css:59-123]().
*   **Page Preflight**: `pdf_page_metadata()` uses `pypdfium2` to inspect total page counts asynchronously.
*   **Max-Pages Constraint**: When configured via `--max-pages N`, the initial selection defaults to at most $N$ pages [tests/unittest/test_kit_gradio_page_range.py:41-48]().
*   **Cross-Slider Behavior**: The two handles can cross over each other in real time. Dragging one handle past the maximum allowed span automatically pushes the opposing handle to enforce the `max-pages` limit without losing focus or resetting the active handle [mineru/resources/gradio_page_range.js:44-66]().

```mermaid
graph TD
    A["FileUpload"] --> B{"Is PDF & Tier != Flash?"}
    B -- "Yes" --> C["pdf_page_metadata"]
    B -- "No" --> D["Hide Page Range Sliders"]
    C --> E{"max_pages configured?"}
    E -- "Yes" --> F["Initialize Range [1, min(total, max_pages)]"]
    E -- "No" --> G["Initialize Range [1, total]"]
    F --> H["Render Dual Sliders & Axis Summary"]
    G --> H
```
*Figure 3.1: Page Range Initialization and Validation Flow.*

Sources: [mineru/kit/gradio/app.py:36-39](), [mineru/kit/gradio/page_range.py:1-86]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_PREFLIGHT["Page Count Inspection"]
        NL_VALIDATE["Max Pages Validation"]
        NL_RANGE["Effective Page Range Computation"]
    end
    subgraph "Code Entity Space"
        CE_PREFLIGHT["mineru.kit.gradio.page_range.pdf_page_metadata"]
        CE_VALIDATE["mineru.kit.gradio.page_range.validate_max_pages"]
        CE_RANGE["mineru.kit.gradio.page_range.effective_page_range"]
    end
    NL_PREFLIGHT --> CE_PREFLIGHT
    NL_VALIDATE --> CE_VALIDATE
    NL_RANGE --> CE_RANGE
```
*Figure 3.2: Bridging Page Range Concepts to Code Entities.*

Sources: [mineru/kit/gradio/page_range.py:1-86](), [tests/unittest/test_kit_gradio_page_range.py:1-170]()

---

## 4. Source Preview Subsystem

The source preview pane utilizes dedicated rendering engines depending on the file type:

*   **PDF.js Integration**: PDF files are rendered using a bundled standalone iframe powered by PDF.js. All core modules, worker scripts, CMaps, and standard fonts are served locally from the Gradio application package without requiring external CDN access. Upon successful parsing, the UI switches to preview the layout PDF (or falls back to the cropped source PDF if layout generation is unavailable).
*   **OFD & HTML Previews**: OFD documents and HTML/MHTML files are rendered through specialized preview adapters (`prepare_source_preview`, `build_html_preview`, `build_mhtml_preview`) [mineru/kit/gradio/app.py:41]() that safely generate viewable representations wrapped in hardened sandboxed `iframe` elements under strict Content Security Policies. The `mineru/kit/gradio/source_preview.py` module handles the injection of CSP and referrer policies, as well as a JavaScript bridge (`_SOURCE_PREVIEW_BRIDGE`) to communicate iframe dimensions back to the parent Gradio frame for proper scaling and navigation guarding [mineru/resources/gradio_source_preview.js:33-62]().

Sources: [mineru/kit/gradio/app.py:41](), [mineru/kit/gradio/source_preview.py:1-174](), [mineru/resources/gradio_source_preview.js:1-135]()

---

## 5. Status Streaming & Lifecycle

During document conversion, the bottom-left status panel tracks progress through discrete steps:
1.  `prepare`: Preparing request payload and validating parameters [mineru/kit/gradio/app.py:45]().
2.  `check`: Checking server health (`/v1/health`) and tiers (`/v1/tiers`).
3.  `submit`: Uploading files and submitting parsing jobs (`/v1/parse/jobs`).
4.  `queue`: Local or remote job queue waiting state [mineru/kit/gradio/app.py:47]().
5.  `process`: Server-side execution (`running`), updating elapsed time counters [mineru/kit/gradio/app.py:46]().
6.  `download`: Fetching and extracting the resulting ZIP archive.
7.  `outputs`: Materializing structured content and rendering HTML/Markdown views [mineru/kit/gradio/app.py:46]().

The `stream_status_updates()` generator interacts with `MinerUApiParser.parse()` via callback hooks to broadcast job status transitions (`queued`, `running`, `completed`, `partial`, `failed`, `canceled`) without increasing HTTP polling overhead [mineru/kit/gradio/app.py:42-51](). The `StatusPanelState` class [mineru/kit/gradio/status.py:17]() manages the internal state and rendering of the status panel, including elapsed time calculations and handling of various status updates [tests/unittest/test_kit_gradio_status.py:24-117]().

Sources: [mineru/kit/gradio/app.py:42-51](), [mineru/kit/gradio/status.py:1-120](), [tests/unittest/test_kit_gradio_status.py:24-117]()

---

## 6. Artifact Rendering & Downloads

Once a job completes, outputs are saved into isolated per-run directories (`output-dir/gradio/<run-id>/`) [mineru/kit/gradio/artifacts.py:153](). The `RunArtifacts` dataclass [mineru/kit/gradio/artifacts.py:58]() tracks all generated file paths. The result view provides two primary tabs:
*   **Markdown Tab**: Renders the complete HTML/Markdown output with syntax-highlighted code blocks, mathematical LaTeX formulae, and embedded tables [mineru/kit/gradio/app.py:92-100]().
*   **JSON Tab**: Displays the syntax-highlighted, read-only view of structured content [mineru/kit/gradio/app.py:101-104]().

The download dropdown button [mineru/kit/gradio/app.py:74-84]() offers packaging into 7 standard export formats: **Markdown**, **JSON**, **HTML**, **DOCX**, **LaTeX**, **EPUB**, and **PDF** [mineru/kit/gradio/app.py:53-61](). Image assets extracted during parsing are normalized with predictable relative paths across all export bundles. The `render_download()` function handles the on-demand generation of these download formats, leveraging the `mineru.render` package [mineru/kit/gradio/artifacts.py:32]().

Sources: [mineru/kit/gradio/app.py:29-84](), [mineru/kit/gradio/artifacts.py:32](), [mineru/kit/gradio/artifacts.py:58-166](), [tests/unittest/test_kit_gradio_download.py:1-66]()

---

## 7. Internationalization (i18n) & Bundled Resources

### i18n Dictionary
All custom user-facing strings are managed by the bilingual dictionary in `mineru/kit/gradio/i18n.py` (`MESSAGES`) [mineru/kit/gradio/i18n.py:9](). The UI detects the browser's preferred language (`navigator.languages`): if Chinese (`zh`) is specified, Simplified Chinese is rendered; otherwise, it falls back to English. Text nodes are localized dynamically on the client side via helper functions [mineru/kit/gradio/app.py:37](). The `translations()` function [mineru/kit/gradio/i18n.py:141]() provides the dictionary in a format consumable by Gradio's internal i18n mechanisms.

### Bundled Static Assets
The application embeds customized CSS (`mineru/resources/gradio_app.css`) [mineru/resources/gradio_app.css:1-12](), frontend event scripts (`mineru/resources/gradio_app.js`) [mineru/resources/gradio_app.js:1-12](), source preview scripts (`mineru/resources/gradio_source_preview.js`), and header templates. These resources ensure that styling and interaction logic remain self-contained without runtime downloads from external repositories. The `_KIT_MENU_CSS` constant [mineru/kit/gradio/app.py:88-150]() defines specific CSS rules for the download menu and result display, overriding default Gradio styles for a consistent user experience.

Sources: [mineru/kit/gradio/app.py:37](), [mineru/kit/gradio/app.py:88-150](), [mineru/kit/gradio/i18n.py:9-141](), [mineru/resources/gradio_app.css:1-12](), [mineru/resources/gradio_app.js:1-12]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/demo.py](demo/demo.py)
- [docs/next/cli/mineru-server.md](docs/next/cli/mineru-server.md)
- [docs/next/decisions/0035-doclib-persistent-token.md](docs/next/decisions/0035-doclib-persistent-token.md)
- [docs/next/errors.md](docs/next/errors.md)
- [docs/next/sdk/doclib-client.md](docs/next/sdk/doclib-client.md)
- [mineru/__init__.py](mineru/__init__.py)
- [mineru/cli/commands/parse.py](mineru/cli/commands/parse.py)
- [mineru/cli/main.py](mineru/cli/main.py)
- [mineru/doclib/__init__.py](mineru/doclib/__init__.py)
- [mineru/doclib/instance_lock.py](mineru/doclib/instance_lock.py)
- [mineru/errors.py](mineru/errors.py)
- [mineru/utils/_private_file_macos.py](mineru/utils/_private_file_macos.py)
- [mineru/utils/private_file.py](mineru/utils/private_file.py)
- [tests/unittest/test_cli_next_command_design.py](tests/unittest/test_cli_next_command_design.py)
- [tests/unittest/test_doclib_auth.py](tests/unittest/test_doclib_auth.py)
- [tests/unittest/test_doclib_instance_lock.py](tests/unittest/test_doclib_instance_lock.py)
- [tests/unittest/test_errors.py](tests/unittest/test_errors.py)
- [tests/unittest/test_private_file_macos.py](tests/unittest/test_private_file_macos.py)
- [tests/unittest/test_private_file_windows.py](tests/unittest/test_private_file_windows.py)
- [tests/unittest/test_sdk_exports.py](tests/unittest/test_sdk_exports.py)

</details>



## Purpose and Scope

The Python SDK provides programmatic access to MinerU's document parsing capabilities, the stateless tool SDK (`mineru.parser`), the stateful local document library client (`DoclibClient`), demonstration scripts (`demo/demo.py`), and a unified OpenAI-compatible error model defined in `mineru/errors.py`. It enables developers to integrate document conversion and document center operations directly into Python applications without needing to invoke the command line interface.

Sources: [`mineru/version.py:1-2`(), [`demo/demo.py:1-36`(), [`mineru/errors.py:1-188`]()

---

## 1. `mineru.parser` Exports & Tool SDK

The primary programmatic entry point for stateless document conversion is the `mineru.parser` package. To prevent heavy startup overhead and optional backend dependencies (such as PyTorch, ONNX runtimes, or OCR engines) when importing the package, MinerU implements PEP 562 lazy exports at the top level [`mineru/__init__.py:46-68`]().

### Core Parser Classes and Functions

*   `parse()`: Synchronous parsing entry point accepting document paths, quality tiers, OCR modes, and page ranges [`mineru/__init__.py:23-26`](), [`demo/demo.py:21-26`]().
*   `parse_async()`: Asynchronous wrapper for non-blocking execution in event loops [`mineru/__init__.py:23-26`]().
*   `MinerUParser`: Local file-type and tier-based dispatch parser [`docs/next/sdk/parser.md:43-73`]().
*   `MinerUApiParser`: API-backed parser that interfaces with v1 uploads, jobs, and files endpoints [`docs/next/sdk/parser.md:39`]().
*   `ParseResult`: The standardized container object holding structured pages, blocks, and rendering methods (`save()`, `to_dict()`, `from_json()`) [`docs/next/sdk/parser.md:38`]().
*   `DocumentParser`: Abstract base contract defining synchronous and asynchronous parsing interface methods [`docs/next/sdk/parser.md:125-131`]().

### Parsing Subsystem Flow

This diagram maps high-level programmatic invocation to the code entities within the parser package, bridging natural language requests to specific code implementations.

**Title: "MinerU Parser Execution Flow"**
```mermaid
graph TD
    UserScript["UserScript"] -- "calls parse(path, tier)" --> parseFunc["mineru.parser.parse"]
    parseFunc -- "instantiates" --> MinerUParserClass["mineru.parser.MinerUParser"]
    MinerUParserClass -- "dispatches based on file_type and tier" --> AnalysisBackend["mineru.backend.analysis"]
    AnalysisBackend -- "produces" --> ParseResultObj["mineru.parser.ParseResult"]
    ParseResultObj -- "can be saved via" --> FileBasedDataWriter["mineru.parser.writer.FileBasedDataWriter"]
```
Sources: [`mineru/__init__.py:23-68`](), [`demo/demo.py:21-30`](), [`tests/unittest/test_sdk_exports.py:12-21`](), [`docs/next/sdk/parser.md:32-41`]()

---

## 2. Local Document Library SDK (`DoclibClient`)

`DoclibClient` is the Product SDK for interacting with the local stateful document library daemon (`mineru server`) [`mineru/doclib/__init__.py:2-7`](). It connects via Unix Domain Socket (UDS) or TCP loopback, managing file ingestion, parsing tasks, caching, and full-text search [`mineru/doclib/__init__.py:2-7`]().

### Initialization and Endpoint Discovery

`DoclibClient` automatically discovers the running daemon via `$MINERU_HOME/doclib.endpoint.json` and handles local authentication using a persistent bearer token [`docs/en/reference/changelog.md:7-7`]():

```python
from pathlib import Path
from mineru.doclib.client import DoclibClient

client = DoclibClient()
status = client.get_server_status()
```
For direct HTTP integrations or explicit connections, a token must be provided [`docs/next/sdk/doclib-client.md:57-59`]():
```python
import os
from mineru.doclib.client import DoclibClient

client = DoclibClient(
    base_url="http://127.0.0.1:15980",  # Actual port from endpoint discovery
    token=os.environ["DOCLIB_TOKEN"],
)
try:
    status = client.get_server_status()
finally:
    client.close()
```
Credential files are protected with private POSIX permissions or native macOS/Windows ACLs [`mineru/utils/private_file.py:14-38`]().

Sources: [`mineru/doclib/client.py:93-117`](), [`mineru/doclib/__init__.py:12`](), [`mineru/__init__.py:24`](), [`tests/unittest/test_sdk_exports.py:25-29`](), [`docs/next/sdk/doclib-client.md:57-59`](), [`docs/en/reference/changelog.md:7-7`](), [`mineru/utils/private_file.py:14-38`]()

### Core Methods and Typed Models

| Method | Description |
| :--- | :--- |
| `ensure_parse(request: ParseRequest)` | Submits or retrieves cached parse jobs using `ParseResponse` status tracking [`mineru/doclib/client.py:131-140`](), [`mineru/doclib/types.py:96-116`](). |
| `list_parses(...)` | Queries parse records and coverage states [`mineru/doclib/client.py:142-145`](). |
| `search(query, ...)` | Performs FTS5 full-text search across indexed documents [`mineru/doclib/client.py:200-203`](). |
| `find(query, ...)` | Searches indexed filenames [`mineru/doclib/client.py:205-208`](). |
| `get_file_by_path(path)` | Retrieves file metadata and associated doc structures [`mineru/doclib/client.py:210-213`](). |

Sources: [`mineru/doclib/client.py:131-290`](), [`mineru/doclib/types.py:96-233`](), [`docs/next/sdk/doclib-client.md:114-172`]()

### Doclib Client Subsystem Flow

This diagram illustrates how client calls flow through the discovery layer to the doclib database store.

**Title: "Doclib Client Request and Discovery Flow"**
```mermaid
graph TD
    ExternalApp["ExternalPythonApplication"] -- "instantiates DoclibClient()" --> DoclibClientClass["mineru.doclib.client.DoclibClient"]
    DoclibClientClass -- "discovers endpoint via" --> EndpointFile["$MINERU_HOME/doclib.endpoint.json"]
    DoclibClientClass -- "sends HTTP requests to" --> DoclibServerRoute["mineru server FastAPI application"]
    DoclibServerRoute -- "queries" --> SQLiteDB["SQLite Database mineru.doclib.database"]
```
Sources: [`mineru/doclib/client.py:93-134`](), [`mineru/doclib/endpoint.py:17-24`]()

---

## 3. Error Model & Exception Hierarchy

MinerU defines an OpenAI-compatible error taxonomy under `mineru/errors.py`, shared across CLI, SDK, and API server interfaces [`mineru/errors.py:1-18`](), [`docs/next/errors.md:11-19`]().

### Error Classes and HTTP Mappings

Errors are rooted at `MineruError`, exposing machine-readable fields such as `code`, `message`, `param`, and `type` [`mineru/errors.py:157-167`](), and supporting downstream mapping in [`tests/unittest/test_errors.py:5-52`]().

| Code | SDK Classification | Retryable | Description |
| :--- | :--- | :--- | :--- |
| `invalid_request` | `InvalidRequestError` | No | Client-side argument, path, or resource violations [`mineru/errors.py:24`](). |
| `page_range_invalid` | `InvalidRequestError` | No | Invalid page range specified [`mineru/errors.py:27`](). |
| `file_not_found` | `NotFoundError` | No | Specified file does not exist [`mineru/errors.py:33`](). |
| `file_too_large` | `InvalidRequestError` | No | Input file exceeds size limits [`mineru/errors.py:32`](). |
| `invalid_api_key` | `Permission/Auth` | No | Invalid or missing API keys [`mineru/errors.py:69`](). |
| `invalid_doclib_token` | `AuthenticationError` | No | Invalid or missing Doclib bearer token [`mineru/errors.py:70`](). |
| `feature_requires_api_key` | `PermissionError_` | No | Feature requires an API key [`mineru/errors.py:71`](). |
| `rate_limit_exceeded` | `MineruError` | Yes | Rate limit exceeded [`mineru/errors.py:75`](). |
| `engine_unavailable` | `EngineError` | Yes | Parsing engine is temporarily unavailable [`mineru/errors.py:78`](). |
| `parse_failed` | `EngineError` | No | General parsing failure [`mineru/errors.py:80`](). |
| `parse_timeout` | `EngineError` | Yes | Parsing operation timed out [`mineru/errors.py:82`](). |
| `server_not_running` | `ServerNotRunningError` | Yes | Local doclib server is not running [`tests/unittest/test_errors.py:133-138`](). |
| `parse_server_unavailable` | `MineruError` | Yes | Parse server is unavailable [`mineru/errors.py:106`](). |
| `quality_tier_unavailable` | `EngineError` | Yes | Requested quality tier is not available [`mineru/errors.py:83`](). |

Sources: [`mineru/errors.py:9-118`](), [`tests/unittest/test_errors.py:5-155`](), [`docs/next/errors.md:29-32`]()

---

## 4. Usage Examples (`demo/demo.py`) and Utilities

The demonstration script `demo/demo.py` illustrates programmatic batch parsing of PDF documents using `mineru.parser.parse()` and local file output writers [`demo/demo.py:10-35`]().

### Example Workflow

```python
from pathlib import Path
from mineru.parser import parse
from mineru.parser.writer import FileBasedDataWriter

def main() -> None:
    demo_dir = Path(__file__).resolve().parent
    pdf_path = demo_dir / "pdfs" / "sample.pdf"
    if not pdf_path.exists():
        return
    result = parse(
        pdf_path,
        tier="standard",
        ocr_mode="auto",
        page_range="all",
    )
    output_dir = demo_dir / "output" / pdf_path.stem
    result.save(FileBasedDataWriter(str(output_dir)))

if __name__ == "__main__":
    main()
```

Sources: [`demo/demo.py:10-36`](), [`mineru/parser/writer.py:1-50`]()

---

# Page: Tasks API & file-parse Server

# Tasks API & file-parse Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cli.yml](.github/workflows/cli.yml)
- [docs/en/usage/file_parse.md](docs/en/usage/file_parse.md)
- [docs/en/usage/tasks.md](docs/en/usage/tasks.md)
- [docs/zh/usage/file_parse.md](docs/zh/usage/file_parse.md)
- [docs/zh/usage/tasks.md](docs/zh/usage/tasks.md)
- [mineru/kit/file_parse/app.py](mineru/kit/file_parse/app.py)
- [mineru/parser/url_source.py](mineru/parser/url_source.py)
- [mineru/tasks/contracts.py](mineru/tasks/contracts.py)
- [scripts/http_api_example.sh](scripts/http_api_example.sh)
- [tests/unittest/test_file_parse.py](tests/unittest/test_file_parse.py)
- [tests/unittest/test_file_parse_http.py](tests/unittest/test_file_parse_http.py)
- [tests/unittest/test_http_api_example_script.py](tests/unittest/test_http_api_example_script.py)
- [tests/unittest/test_task_tiers.py](tests/unittest/test_task_tiers.py)
- [tests/unittest/test_tasks_sdk.py](tests/unittest/test_tasks_sdk.py)
- [tests/unittest/test_url_source_security.py](tests/unittest/test_url_source_security.py)

</details>



This page covers the asynchronous `/v1/tasks` manifest workflow implemented in `mineru/tasks` (covering contracts, service, and HTTP routing) alongside the synchronous single-file `mineru-kit file-parse-server`, its client library, and reference example scripts.

Sources: [docs/en/usage/tasks.md:1-5](), [mineru/tasks/http.py:1-35]()

---

## 1. Tasks API Workflow & Contracts

The `/v1/tasks` subsystem provides an asynchronous, batch-oriented document parsing protocol. Rather than uploading files inline with multipart forms, clients submit a JSON manifest describing files and parsing options, receive a task handle with a unique `task_id`, upload files via signed or direct upload links where required, and poll for completion.

### Endpoint Overview
* `POST /v1/tasks`: Submits a JSON manifest containing task options and a list of file inputs [docs/en/usage/tasks.md:13-15](). Returns a `202 Accepted` response with upload descriptors for missing sources.
* `GET /v1/tasks/{task_id}`: Retrieves aggregate task progress and per-file status/error details [docs/en/usage/tasks.md:13-17]().
* `POST /v1/tasks/{task_id}/cancel`: Cancels an active or waiting task, terminating pending file processing while preserving completed artifacts [docs/en/usage/tasks.md:13-18]().
* `PUT /v1/tasks/{task_id}/uploads/{file_id}`: Upload endpoint for pushing binary file streams when `upload` descriptors are provided [docs/en/usage/tasks.md:13-16]().

Sources: [docs/en/usage/tasks.md:13-21](), [mineru/tasks/http.py:82-127]()

---

## 2. Tasks Service & Execution Subsystem (`mineru/tasks`)

The internal logic governing task lifecycle management, validation, and execution is housed under `mineru/tasks` [mineru/tasks/http.py:1-35]().

### Request Parsing and Validation
HTTP request bodies are ingested by `mineru/tasks/http.py`, which uses `_read_submission()` to validate the incoming JSON payload against `CreateTaskRequest` and `UploadTaskOptions` [mineru/tasks/http.py:36-46](). It normalizes page ranges via `normalize_page_range_input()`, strips duplicate output formats, and builds internal task structures [mineru/tasks/http.py:47-56](). Additionally, `_retention_lease()` extracts Router result lease headers to manage worker memory lifecycle [mineru/tasks/http.py:68-80]().

Title: Tasks Request Ingestion Flow
```mermaid
graph TD
    A["POST /v1/tasks"] --> B["_read_submission"]
    B --> C["CreateTaskRequest"]
    C --> D["UploadTaskOptions"]
    C --> E["TaskFileInput"]
    D --> F["normalize_page_range_input"]
    E --> F
    F --> G["TaskStore"]
```
Sources: [mineru/tasks/http.py:36-80](), [mineru/tasks/contracts.py:113-116]()

### Serialization and Payloads
Response payloads are serialized using helper functions like `create_task_payload()` for initial submissions and `task_payload()` for detailed polling queries [mineru/tasks/http.py:133-170](). File upload descriptors are dynamically generated via `_upload_descriptor()` when files reside in a `waiting-file` state and the task expiration window (`TASK_UPLOAD_TTL`) has not elapsed [mineru/tasks/http.py:88-104](). Individual file payload rendering is handled by `_file_payload()` [mineru/tasks/http.py:107-130]().

Title: Tasks Payload Serialization Architecture
```mermaid
graph TD
    A["TaskRecord"] --> B["task_payload"]
    B --> C["TaskDetailResponse"]
    C --> D["TaskProgress"]
    C --> E["TaskFileDetail"]
    E --> F["_file_payload"]
    F --> G["_upload_descriptor"]
```
Sources: [mineru/tasks/http.py:88-170](), [mineru/tasks/service.py:33-33]()

---

## 3. Synchronous `file-parse-server` & Client (`mineru/kit/file_parse`)

For clients requiring a direct, synchronous single-file interface instead of the asynchronous manifest workflow, `mineru-kit file-parse-server` provides a wrapper API (`/v1/file_parse`) [tests/unittest/test_file_parse_http.py:41-45]().

### Synchronous Wrapper Architecture
The server ingests a single multipart file upload through `_receive_file()`, translates the request into the underlying asynchronous Tasks protocol via `TaskClient`, handles uploading, polls for completion, and returns the binary parse result stream directly in the HTTP response [tests/unittest/test_file_parse.py:27-34](), [mineru/kit/file_parse/app.py:138-169]().

* **`FileParseSettings`**: Configures base URLs, timeouts, polling intervals, and authentication tokens for communicating with the target backend [tests/unittest/test_file_parse.py:27-34]().
* **`TaskClient`**: Programmatic client abstraction that wraps multi-step submission, upload negotiation, status polling, and result downloading into a synchronous API [tests/unittest/test_file_parse.py:29-29]().
* **`RecordStore`**: Manages temporary file states and local recovery records for interrupted requests [tests/unittest/test_file_parse.py:32-32]().
* **`ReceiveTimeoutMiddleware`**: Enforces independent idle timeouts on request body chunks during file ingestion [mineru/kit/file_parse/app.py:52-78]().
* **`TemporaryFileResponse`**: Subclass of `FileResponse` ensuring temporary files are safely unlinked using a `finally` block regardless of transmission outcome [mineru/kit/file_parse/app.py:80-89]().

Title: File-Parse Synchronous Wrapper Dataflow
```mermaid
graph TD
    A["POST /v1/file_parse"] --> B["ReceiveTimeoutMiddleware"]
    B --> C["_receive_file"]
    C --> D["FileParseService"]
    D --> E["TaskClient"]
    E --> F["RecordStore"]
    F --> G["TemporaryFileResponse"]
```
Sources: [tests/unittest/test_file_parse.py:27-34](), [mineru/kit/file_parse/app.py:52-89](), [mineru/kit/file_parse/app.py:138-169]()

---

## 4. Tier Selection & Validation Rules

Tier enforcement handles PDF/image inputs specifically, while native document formats (Office, HTML, etc.) default to `flash` mode [docs/en/usage/tasks.md:52-58]().

* **Default Selection**: When `tier` is omitted or `null`, services select the first supported tier in the order `standard` → `basic` → `flash` → `advanced` [docs/en/usage/tasks.md:54-54]().
* **Unsupported Tiers**: Explicitly unsupported tiers reject the entire task creation with a `400 invalid_request` response (`error.param="tier"`) [docs/en/usage/tasks.md:55-55]().
* **Filename Validation**: `TaskFileInput` models enforce strict checks via `validate_parse_filename()` to reject control characters, path traversals (`../`), colons, and absolute paths [mineru/tasks/contracts.py:58-75]().

Sources: [docs/en/usage/tasks.md:52-58](), [mineru/tasks/contracts.py:58-75]()

---

## 5. Example Scripts & Integration Testing

End-to-end workflows are validated via integration test suites and example scripts located in the repository.

### Test Harnesses and Utilities
* **`_Server`**: Manages dedicated socket binding and Uvicorn server instances running in background threads for integration testing [tests/unittest/test_http_api_example_script.py:18-32]().
* **`_LiveService`**: Configures live test fixtures supporting both direct API server instances and cascaded `Router` topologies over real TCP ports [tests/unittest/test_task_http.py:88-128]().
* **`Upstream`**: Mock upstream server simulating cloud-based SaaS endpoints, object storage upload redirection, and failure injection points for recovery testing [tests/unittest/test_file_parse.py:48-72]().

Sources: [tests/unittest/test_file_parse.py:48-105](), [tests/unittest/test_http_api_example_script.py:18-63](), [tests/unittest/test_task_http.py:88-128]()

---

# Page: Deployment & Hardware

# Deployment & Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/china/Dockerfile](docker/china/Dockerfile)
- [docker/compose.yaml](docker/compose.yaml)
- [docker/global/Dockerfile](docker/global/Dockerfile)
- [docs/en/quick_start/docker_deployment.md](docs/en/quick_start/docker_deployment.md)
- [docs/en/usage/advanced_cli_parameters.md](docs/en/usage/advanced_cli_parameters.md)
- [docs/zh/quick_start/docker_deployment.md](docs/zh/quick_start/docker_deployment.md)
- [docs/zh/usage/advanced_cli_parameters.md](docs/zh/usage/advanced_cli_parameters.md)

</details>



This page provides a high-level overview of deployment options and hardware accelerator support for MinerU 4.x. MinerU supports flexible containerized deployments via Docker and Docker Compose, alongside cross-platform hardware acceleration spanning NVIDIA, AMD, and diverse domestic accelerators.

For detailed instructions on container builds, regional Dockerfiles, and compose profiles, see [Docker Deployment](#6.1). For specific configurations regarding hardware accelerators, device-specific runtimes, and environment variables, see [Hardware Acceleration](#6.2).

---

## Docker Deployment & Compose Profiles

MinerU provides containerized environments optimized for production deployments and multi-service orchestration [docs/en/quick_start/docker_deployment.md:17-25]().

### Regional Dockerfiles & Baked-in Models
Two primary Dockerfile variants are maintained:
- **Global Dockerfile** (`docker/global/Dockerfile`): Uses official `vllm/vllm-openai` base images and fetches model weights from Hugging Face [docker/global/Dockerfile:1-25]().
- **China Dockerfile** (`docker/china/Dockerfile`): Uses DaoCloud-mirrored base images and ModelScope for domestic model weight retrieval [docker/china/Dockerfile:1-25]().

Both images install `mineru[torch]` and pre-download standard models during the build phase while locking runtime selection with `MINERU_MODEL_SOURCE=local` [docker/global/Dockerfile:15-27](), [docker/china/Dockerfile:15-27]().

### Compose Profiles
The repository provides a `docker/compose.yaml` file defining distinct service profiles (`openai-server`, `api`, `router`, and `webui`) [docker/compose.yaml:1-132](). The following diagram illustrates how these compose services map to container execution entrypoints and `mineru-kit` command line interfaces:

**Docker Service and Entrypoint Mapping**
```mermaid
graph TD
    subgraph "Compose_Profiles"
        "openai_server_profile"["openai-server"] --> "mineru_openai_server"["mineru-openai-server"]
        "api_profile"["api"] --> "mineru_api"["mineru-api"]
        "router_profile"["router"] --> "mineru_router"["mineru-router"]
        "webui_profile"["webui"] --> "mineru_webui"["mineru-webui"]
    end

    subgraph "Container_Runtime"
        "mineru_openai_server" --> |"mineru-kit vlm-server"| "vlm_server_cmd"["vlm-server"]
        "mineru_api" --> |"mineru-kit api-server"| "api-server"]
        "mineru_router" --> |"mineru-kit router"| "router"]
        "mineru_webui" --> |"mineru-kit webui"| "webui"]
    end

    subgraph "Hardware_Reservation"
        "mineru_openai_server" --> "nvidia_reservation"["NVIDIA GPU Reservation"]
        "mineru_api" --> "nvidia_reservation"
        "mineru_router" --> "nvidia_reservation"
        "mineru_webui" --> "nvidia_reservation"
    end
```
Sources: [docker/compose.yaml:1-132](), [docs/en/quick_start/docker_deployment.md:69-86]()

For complete details on building images, provenance checks, and running compose setups, see [Docker Deployment](#6.1).

Sources: [docker/global/Dockerfile:1-27](), [docker/china/Dockerfile:1-27](), [docker/compose.yaml:1-132](), [docs/en/quick_start/docker_deployment.md:1-93]()

---

## Hardware Acceleration & Accelerator Ecosystems

MinerU abstracts hardware acceleration to support standard GPU architectures as well as specialized domestic processors. Device selection and backend routing are controlled via environment variables such as `MINERU_MODEL_SMALL_BACKEND` and `MINERU_MODEL_VLM_ENGINE`, alongside device visibility masks like `CUDA_VISIBLE_DEVICES` [docker/global/Dockerfile:19-21](), [docs/en/usage/advanced_cli_parameters.md:12-21]().

### Supported Hardware Families
- **NVIDIA & AMD**: Standard CUDA and ROCm runtimes via `vLLM` and PyTorch backends.
- **Domestic Accelerators**: Dedicated container configurations and runtime bindings for Huawei Ascend (NPU), Cambricon (MLU), METAX (MACA), Enflame (GCU), MooreThreads (MUSA), Iluvatar (Corex), Hygon (DCU), and Kunlunxin (KXPU).

The relationship between environment variable flags, device runtimes, and hardware targets is structured as follows:

**Hardware Acceleration Mapping**
```mermaid
graph LR
    subgraph "Environment_Variables"
        "env_small"["MINERU_MODEL_SMALL_BACKEND"]
        "env_vlm"["MINERU_MODEL_VLM_ENGINE"]
        "env_cuda"["CUDA_VISIBLE_DEVICES"]
    end

    subgraph "Execution_Backends"
        "vllm_runtime"["vLLM Runtime"]
        "lmdeploy_runtime"["LMDeploy Runtime"]
        "torch_backend"["Torch Small Backend"]
    end

    subgraph "Hardware_Targets"
        "nvidia_cuda"["NVIDIA CUDA"]
        "huawei_npu"["Huawei Ascend NPU"]
        "domestic_accelerators"["Domestic Accelerators"]
    end

    "env_small" --> "torch_backend"
    "env_vlm" --> "vllm_runtime"
    "env_vlm" --> "lmdeploy_runtime"
    "env_cuda" --> "nvidia_cuda"

    "torch_backend" --> "nvidia_cuda"
    "torch_backend" --> "huawei_npu"
    "vllm_runtime" --> "nvidia_cuda"
    "vllm_runtime" --> "domestic_accelerators"
    "lmdeploy_runtime" --> "domestic_accelerators"
```
Sources: [docker/china/Dockerfile:19-21](), [docker/global/Dockerfile:19-21](), [docker/compose.yaml:1-132]()

For deep-dive documentation on vendor-specific Dockerfiles, environment variables, and hardware tuning, see [Hardware Acceleration](#6.2).

Sources: [docker/china/Dockerfile:1-27](), [docker/global/Dockerfile:1-27](), [docs/en/quick_start/docker_deployment.md:1-3](), [docker/compose.yaml:1-132]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/china/Dockerfile](docker/china/Dockerfile)
- [docker/compose.yaml](docker/compose.yaml)
- [docker/global/Dockerfile](docker/global/Dockerfile)
- [docs/en/quick_start/docker_deployment.md](docs/en/quick_start/docker_deployment.md)
- [docs/en/usage/advanced_cli_parameters.md](docs/en/usage/advanced_cli_parameters.md)
- [docs/zh/quick_start/docker_deployment.md](docs/zh/quick_start/docker_deployment.md)
- [docs/zh/usage/advanced_cli_parameters.md](docs/zh/usage/advanced_cli_parameters.md)

</details>



This page covers the technical implementation of MinerU's containerized deployment architecture. It details the differences between Global and China Dockerfiles, build-time model pre-downloading via `mineru-kit models download`, runtime configuration through `MINERU_MODEL_SOURCE=local`, image provenance, and multi-service orchestration using `docker/compose.yaml` profiles (`webui`, `api`, `router`, `openai-server`).

Sources: [docs/en/quick_start/docker_deployment.md:1-15](), [docs/zh/quick_start/docker_deployment.md:1-16]()

---

## 1. Global vs. China Dockerfiles

MinerU provides two primary Dockerfiles optimized for standard NVIDIA GPU environments: `docker/global/Dockerfile` and `docker/china/Dockerfile`. Both base their images on official or mirrored `vllm-openai` environments (`vllm/vllm-openai:v0.21.0`) which support Volta, Turing, Ampere, Ada Lovelace, Hopper, and Blackwell architectures (`7.0 <= Compute Capability <= 12.1`) [docker/global/Dockerfile:1-5](), [docker/china/Dockerfile:1-5]().

The primary divergence between the two configurations lies in regional mirror selection, package index routing, and model source repositories:
- **Global Configuration (`docker/global/Dockerfile`)**: Pulls base images from Docker Hub, installs `mineru[torch]>=4.0,<5` from PyPI, and downloads model weights via `mineru-kit models download` with `-s huggingface` [docker/global/Dockerfile:5-24]().
- **China Configuration (`docker/china/Dockerfile`)**: Pulls mirrored base images from `docker.m.daocloud.io`, installs packages using the Aliyun PyPI mirror (`-i https://mirrors.aliyun.com/pypi/simple`), and downloads models via `-s modelscope` [docker/china/Dockerfile:5-24]().

### Image Provenance and Version Checks

The release images install the package-index range `mineru[torch]>=4.0,<5` and do **not** bake the repository checkout directly into the release artifact unless explicitly customized. To pin exact versions for reproducible production deployments, users must modify the install specifier to an exact version (e.g., `mineru[torch]==4.1.2`) [docs/en/quick_start/docker_deployment.md:17-35]().

### Build and Runtime Architecture

```mermaid
graph TD
    subgraph BuildPhase["Build Phase"]
        BaseImg["vllm_openai_Base_Image"] --> LibGL["Install_libgl1"]
        LibGL --> PipInstall["Install_MinerU_Torch"]
        PipInstall --> ModelDL["mineru-kit_models_download"]
    end

    subgraph RuntimePhase["Runtime Phase"]
        ModelDL --> EnvSetup["ENV_MINERU_MODEL_SOURCE_local"]
        EnvSetup --> Entrypoint["ENTRYPOINT_bash_exec"]
    end

    subgraph RegionalVariants["Regional Variants"]
        Global["docker/global/Dockerfile (Hugging Face)"]
        China["docker/china/Dockerfile (ModelScope)"]
    end

    Global -.-> ModelDL
    China -.-> ModelDL
```
Title: "Docker Build and Runtime Pipeline"
Sources: [docker/global/Dockerfile:1-27](), [docker/china/Dockerfile:1-27](), [docs/en/quick_start/docker_deployment.md:17-35]()

---

## 2. Baked-in Model Downloads & Entrypoint Configuration

To minimize container startup time and eliminate runtime network dependencies during inference, MinerU pre-downloads model weights directly into the container image during the `docker build` phase.

### Build-Time Environment Locking
Both Dockerfiles explicitly define environment variables to align build-time model downloads with runtime expectations, even when building on non-GPU build agents [docker/global/Dockerfile:19-21](), [docker/china/Dockerfile:19-21]():
```dockerfile
ENV MINERU_MODEL_SMALL_BACKEND=torch \
    MINERU_MODEL_VLM_ENGINE=vllm
```

The build process executes `mineru-kit models download` to fetch the standard tier small backend weights and original VLM weights [docker/global/Dockerfile:24](), [docker/china/Dockerfile:24]():
- Global: `mineru-kit models download --tier standard --small-backend torch --vlm-engine vllm -s huggingface` [docker/global/Dockerfile:24]()
- China: `mineru-kit models download --tier standard --small-backend torch --vlm-engine vllm -s modelscope` [docker/china/Dockerfile:24]()

### The `MINERU_MODEL_SOURCE=local` Entrypoint
To ensure the application uses these pre-baked local model weights instead of attempting remote fetches or looking up user home directories, the containers enforce a strict entrypoint wrapper [docker/global/Dockerfile:27](), [docker/china/Dockerfile:27]():
```dockerfile
ENTRYPOINT ["/bin/bash", "-c", "export MINERU_MODEL_SOURCE=local && exec \"$@\"", "--"]
```
This forces `MINERU_MODEL_SOURCE=local` into the execution environment of any subsequent `mineru-kit` or CLI command.

Sources: [docker/global/Dockerfile:19-27](), [docker/china/Dockerfile:19-27]()

---

## 3. Docker Compose Profiles and Service Orchestration

The `docker/compose.yaml` configuration orchestrates containerized deployment across four distinct operational profiles: `webui`, `api`, `router`, and `openai-server` [docker/compose.yaml:1-132](). Each service mounts shared host runtime settings, sets `MINERU_MODEL_SOURCE: local`, configures `ipc: host` for high-performance tensor sharing, and reserves NVIDIA GPU devices [docker/compose.yaml:1-132]().

### Service Profile Reference

| Profile Name | Service Identifier | Default Port | Entrypoint / Command | Primary Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `openai-server` | `mineru-openai-server` | `30000` | `mineru-kit vlm-server --host 0.0.0.0 --port 30000` [docker/compose.yaml:2-17]() | OpenAI-compatible VLM inference server [docs/en/quick_start/docker_deployment.md:85]() |
| `api` | `mineru-api` | `8000` | `mineru-kit api-server --host 0.0.0.0 --port 8000` [docker/compose.yaml:33-48]() | V1 Document Parsing REST API server [docs/en/quick_start/docker_deployment.md:83]() |
| `router` | `mineru-router` | `8002` | `mineru-kit router --host 0.0.0.0 --port 8002 --local-gpus auto` [docker/compose.yaml:63-80]() | Multi-worker proxy and load-balancing entrypoint [docs/en/quick_start/docker_deployment.md:84]() |
| `webui` | `mineru-webui` | `7860` | `mineru-kit webui --server-name 0.0.0.0 --server-port 7860` [docker/compose.yaml:104-119]() | Gradio-based interactive document parser UI [docs/en/quick_start/docker_deployment.md:82]() |

### Compose Service Architecture (Natural Language to Code Entities)

```mermaid
graph TD
    subgraph ComposeProfiles["Compose Profiles"]
        ProfOpenAI["profile: openai-server"]
        ProfApi["profile: api"]
        ProfRouter["profile: router"]
        ProfWebUI["profile: webui"]
    end

    subgraph ContainerServices["Container Services"]
        ServOpenAI["mineru-openai-server (mineru-kit vlm-server)"]
        ServApi["mineru-api (mineru-kit api-server)"]
        ServRouter["mineru-router (mineru-kit router)"]
        ServWebUI["mineru-webui (mineru-kit webui)"]
    end

    subgraph HardwareAllocation["Hardware Allocation"]
        NvidiaGPU["NVIDIA_Device_Reservation (device_ids: [0])"]
    end

    ProfOpenAI --> ServOpenAI
    ProfApi --> ServApi
    ProfRouter --> ServRouter
    ProfWebUI --> ServWebUI

    ServOpenAI -.-> NvidiaGPU
    ServApi -.-> NvidiaGPU
    ServRouter -.-> NvidiaGPU
    ServWebUI -.-> NvidiaGPU
```
Title: "Compose Service Architecture mapping profiles to runtime entrypoints"
Sources: [docker/compose.yaml:1-132](), [docs/en/quick_start/docker_deployment.md:74-86]()

### Multi-GPU Configuration

For services that utilize GPUs, the `deploy.resources.reservations.devices` section in `docker/compose.yaml` allows specifying which NVIDIA GPUs to use. For example, `device_ids: ["0"]` reserves the first GPU. To use multiple GPUs, this can be modified to `device_ids: ["0", "1"]` [docker/compose.yaml:30]().

The `mineru-router` service can manage multiple `api-server` instances across different GPUs. It can either launch local workers on specified GPUs using `--local-gpus` (e.g., `--local-gpus 0,1,2,3`) or aggregate existing upstream `mineru-api` services [docker/compose.yaml:79-89](), [docs/en/usage/advanced_cli_parameters.md:53-56]().

```mermaid
graph TD
    User["User/Client"] --> Router["mineru-router (Port 8002)"]

    subgraph GPU_Workers["GPU Workers (Managed by Router)"]
        Router -- "Spawns/Manages" --> APIWorker1["mineru-kit api-server (GPU 0)"]
        Router -- "Spawns/Manages" --> APIWorker2["mineru-kit api-server (GPU 1)"]
        Router -- "Spawns/Manages" --> APIWorkerN["... (GPU N)"]
    end

    subgraph External_Services["External Services (Aggregated by Router)"]
        Router -- "Proxies to" --> UpstreamAPI1["mineru-api-1 (Port 8000)"]
        Router -- "Proxies to" --> UpstreamAPI2["mineru-api-2 (Port 8001)"]
    end

    APIWorker1 -.-> NvidiaGPU0["NVIDIA GPU 0"]
    APIWorker2 -.-> NvidiaGPU1["NVIDIA GPU 1"]
    APIWorkerN -.-> NvidiaGPUN["NVIDIA GPU N"]

    UpstreamAPI1 -.-> NvidiaGPU_Ext1["External NVIDIA GPU X"]
    UpstreamAPI2 -.-> NvidiaGPU_Ext2["External NVIDIA GPU Y"]

    style Router fill:#fff,stroke:#333,stroke-width:2px
    style APIWorker1 fill:#fff,stroke:#333,stroke-width:1px
    style APIWorker2 fill:#fff,stroke:#333,stroke-width:1px
    style APIWorkerN fill:#fff,stroke:#333,stroke-width:1px
    style UpstreamAPI1 fill:#fff,stroke:#333,stroke-width:1px
    style UpstreamAPI2 fill:#fff,stroke:#333,stroke-width:1px
```
Title: "Router Multi-GPU and Upstream Service Management"
Sources: [docker/compose.yaml:79-89](), [docs/en/usage/advanced_cli_parameters.md:53-56]()

Sources:
- `docker/global/Dockerfile:1-27`
- `docker/china/Dockerfile:1-28`
- `docker/compose.yaml:1-133`
- `docs/en/quick_start/docker_deployment.md:1-95`
- `docs/zh/quick_start/docker_deployment.md:1-95`
- `docs/en/usage/advanced_cli_parameters.md:53-56`
- `docs/zh/usage/advanced_cli_parameters.md:53-57`

---

# Page: Hardware Acceleration

# Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/china/corex.Dockerfile](docker/china/corex.Dockerfile)
- [docker/china/dcu.Dockerfile](docker/china/dcu.Dockerfile)
- [docker/china/gcu.Dockerfile](docker/china/gcu.Dockerfile)
- [docker/china/kxpu.Dockerfile](docker/china/kxpu.Dockerfile)
- [docker/china/maca.Dockerfile](docker/china/maca.Dockerfile)
- [docker/china/mlu.Dockerfile](docker/china/mlu.Dockerfile)
- [docker/china/musa.Dockerfile](docker/china/musa.Dockerfile)
- [docker/china/npu.Dockerfile](docker/china/npu.Dockerfile)
- [docker/china/ppu.Dockerfile](docker/china/ppu.Dockerfile)
- [docs/next/cli/mineru-kit-api-server.md](docs/next/cli/mineru-kit-api-server.md)
- [docs/next/cli/mineru-kit-hardware.md](docs/next/cli/mineru-kit-hardware.md)
- [docs/next/decisions/0017-mineru-kit-api-server-command.md](docs/next/decisions/0017-mineru-kit-api-server-command.md)
- [docs/next/onnx-device.md](docs/next/onnx-device.md)
- [docs/next/tiers.md](docs/next/tiers.md)
- [mineru/kit/commands/__init__.py](mineru/kit/commands/__init__.py)
- [mineru/kit/commands/hardware.py](mineru/kit/commands/hardware.py)
- [mineru/model/runtime/gpu.py](mineru/model/runtime/gpu.py)
- [mineru/model/runtime/hardware.py](mineru/model/runtime/hardware.py)
- [mineru/model/runtime/hardware_probe.py](mineru/model/runtime/hardware_probe.py)
- [mineru/model/runtime/hardware_system.py](mineru/model/runtime/hardware_system.py)
- [mineru/model/runtime/hardware_types.py](mineru/model/runtime/hardware_types.py)
- [mineru/model/runtime/onnx_calibration_cache.py](mineru/model/runtime/onnx_calibration_cache.py)
- [mineru/model/runtime/onnx_device.py](mineru/model/runtime/onnx_device.py)
- [mineru/model/runtime/tier_recommendation.py](mineru/model/runtime/tier_recommendation.py)
- [mineru/model/runtime/windows_gpu.py](mineru/model/runtime/windows_gpu.py)
- [tests/unittest/test_gpu_memory.py](tests/unittest/test_gpu_memory.py)
- [tests/unittest/test_gpu_policy.py](tests/unittest/test_gpu_policy.py)
- [tests/unittest/test_hardware_info.py](tests/unittest/test_hardware_info.py)
- [tests/unittest/test_hardware_recommendation.py](tests/unittest/test_hardware_recommendation.py)
- [tests/unittest/test_hardware_runtime_output.py](tests/unittest/test_hardware_runtime_output.py)
- [tests/unittest/test_onnx_device_selection.py](tests/unittest/test_onnx_device_selection.py)
- [tests/unittest/test_tier_recommendation.py](tests/unittest/test_tier_recommendation.py)

</details>



## Purpose and Scope
This page details the hardware acceleration architecture in MinerU 4.x, covering standard hardware (NVIDIA GPUs, Apple Silicon) alongside a comprehensive ecosystem of domestic AI accelerators (Ascend NPU, Cambricon MLU, METAX MACA, Enflame GCU, MooreThreads MUSA, Iluvatar Corex, Hygon DCU, Kunlunxin KXPU, and T-Head PPU). It documents per-vendor Dockerfiles, process-local hardware probing via `mineru-kit hardware`, runtime environment variables (`MINERU_MODEL_VLM_SERVER_URL`, `MINERU_MODEL_VLM_API_KEY`, `MINERU_MODEL_ONNX_DEVICE`), automatic tier recommendation logic, and ONNX calibration caching.

Sources: [docker/china/npu.Dockerfile:1-35](), [mineru/kit/commands/hardware.py:1-51](), [mineru/model/runtime/tier_recommendation.py:68-150]()

---

## Device Detection & Hardware Probing

MinerU inspects execution hardware at runtime to select appropriate execution providers and backends for PyTorch, ONNX Runtime, vLLM, and LMDeploy [mineru/kit/commands/hardware.py:79-148](). The `mineru-kit hardware` command suite and `recommend_tiers()` function evaluate runtime availability and ONNX/Torch selection status without prematurely mutating global state [mineru/kit/commands/hardware.py:1-23](), [mineru/model/runtime/tier_recommendation.py:68-76]().

The automatic recommendation system (`mineru.model.runtime.tier_recommendation.recommend_tiers`) combines small model backend device conclusions with process-available CPU core counts (`effective_cpu_count`) to establish API tier ceilings (`flash`, `basic`, `standard`, `advanced`) [mineru/model/runtime/tier_recommendation.py:68-130]().

### Hardware Detection and Entity Mapping
The following diagram bridges natural language accelerator and probing concepts to code entities within the codebase.

**Title: "Hardware Detection and Entity Mapping"**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        HW_DETECT["HardwareDetection"]
        CPU_AFFINITY["CPUAffinityAndQuota"]
        SMALL_BACKEND["SmallModelBackendSelection"]
    end

    subgraph "Code_Entity_Space"
        REC_TIERS["mineru.model.runtime.tier_recommendation.recommend_tiers"]
        EFF_CPU["mineru.model.runtime.cpu_threads.effective_cpu_count"]
        RESOLVE_SM["mineru.model.runtime.device.resolve_small_model_backend"]
        RENDER_PROBE["mineru.kit.commands.hardware._render_runtime_probe"]
    end

    HW_DETECT --> REC_TIERS
    CPU_AFFINITY --> EFF_CPU
    SMALL_BACKEND --> RESOLVE_SM
    REC_TIERS --> EFF_CPU
    REC_TIERS --> RESOLVE_SM
    RESOLVE_SM --> RENDER_PROBE
```
Sources: [mineru/kit/commands/hardware.py:79-148](), [mineru/model/runtime/tier_recommendation.py:68-95]()

---

## ONNX Device Selection & Calibration

For ONNX-backed small models, MinerU implements process-local ONNX selection with persisted preferences (`cpu` or `gpu`) under `mineru/model/runtime/onnx_device.py`.

### Device Strategies & WebGPU/DirectML
* **Windows (DirectML)**: Leverages D3D12 UMA attributes, high-performance DXGI ordering, and LUID matching [docs/next/onnx-device.md:31-40]().
* **Linux (WebGPU)**: Utilizes native `onnxruntime-ep-webgpu` via Dawn and Vulkan, applying strict physical device constraints and architecture policies for Intel, AMD, and NVIDIA hardware [docs/next/onnx-device.md:43-90]().

Calibration records are persisted and inspected via `inspect_calibration_record()` and managed through `mineru/model/runtime/onnx_calibration_cache.py` to avoid redundant speed tests [mineru/model/runtime/tier_recommendation.py:104-122]().

Sources: [docs/next/onnx-device.md:1-159](), [mineru/model/runtime/onnx_calibration_cache.py:1-1](), [mineru/model/runtime/tier_recommendation.py:94-125]()

---

## Supported Accelerators & Vendor Dockerfiles

MinerU maintains dedicated container specifications and integration guides across multiple hardware platforms under `docker/china/`.

### Accelerator Summary Table

| Accelerator | Symbol | Visibility Env Var | SMI Tool | Primary Dockerfile / Source |
| :--- | :--- | :--- | :--- | :--- |
| Huawei Ascend | `npu` | `ASCEND_RT_VISIBLE_DEVICES` | `npu-smi` | `docker/china/npu.Dockerfile` [docker/china/npu.Dockerfile:3]() |
| Cambricon | `mlu` | `MLU_VISIBLE_DEVICES` | `cnmon` | `docker/china/mlu.Dockerfile` [docker/china/mlu.Dockerfile:3]() |
| METAX | `maca` | `CUDA_VISIBLE_DEVICES` | `mx-smi` | `docker/china/maca.Dockerfile` [docker/china/maca.Dockerfile:3]() |
| T-Head PPU | `ppu` | `PPU_VISIBLE_DEVICES` | `ppu-smi` | `docker/china/ppu.Dockerfile` [docker/china/ppu.Dockerfile:3]() |
| Kunlunxin | `kxpu` | `XPU_VISIBLE_DEVICES` | `xpu-smi` | `docker/china/kxpu.Dockerfile` |
| Hygon DCU | `dcu` | `HIP_VISIBLE_DEVICES` | `hy-smi` | `docker/china/dcu.Dockerfile` |
| Enflame | `gcu` | `TOPS_VISIBLE_DEVICES` | `efsmi` | `docker/china/gcu.Dockerfile:2()` |
| MooreThreads | `musa` | `MTHREADS_VISIBLE_DEVICES` | `mthreads-gmi` | `docker/china/musa.Dockerfile:2()` |
| Iluvatar | `corex` | `CUDA_VISIBLE_DEVICES` | `ixsmi` | `docker/china/corex.Dockerfile` |

Sources: [docker/china/npu.Dockerfile:1-35](), [docker/china/ppu.Dockerfile:1-34](), [docker/china/maca.Dockerfile:1-38](), [docker/china/mlu.Dockerfile:1-44](), [docker/china/gcu.Dockerfile:1-30](), [docker/china/musa.Dockerfile:1-35]()

---

## VLM Engine Configuration & Environment Variables

The VLM backend integrates specialized configuration parameters for domestic accelerators when managing `vllm` and `lmdeploy` inference servers.

### Key Environment Variables
* `MINERU_MODEL_ONNX_DEVICE`: Controls ONNX small model stack placement (`cpu`, `gpu`, or `auto`) [docs/next/onnx-device.md:3-11]().
* `MINERU_MODEL_VLM_SERVER_URL`: Specifies the URL for a remote VLM service [docs/next/cli/mineru-kit-api-server.md:164]().
* `MINERU_MODEL_VLM_API_KEY`: Provides the Bearer Key for remote VLM services [docs/next/cli/mineru-kit-api-server.md:175]().
* `MINERU_MODEL_SOURCE`: Controls model weight resolution, configured as `local` inside container environments to leverage pre-downloaded weights [docker/china/npu.Dockerfile:31-35](), [docker/china/ppu.Dockerfile:30-34]().

Sources: [docker/china/npu.Dockerfile:31-35](), [docker/china/ppu.Dockerfile:30-34](), [docker/china/maca.Dockerfile:34-38](), [docs/next/onnx-device.md:3-15](), [docs/next/cli/mineru-kit-api-server.md:164-175]()

---

## Memory Management & Optimization Strategies

To prevent Out-Of-Memory (OOM) errors during heavy batch parsing, MinerU implements explicit calibration caching and device-agnostic cache handlers.

### Memory Lifecycle and Entity Mapping
The following diagram bridges natural language memory and cache concepts to the code functions and runtime APIs responsible for VRAM and calibration management.

**Title: "Memory Lifecycle and Entity Mapping"**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CACHE_CLEAN["CacheCleanup"]
        ONNX_CALIB_CACHE["ONNXCalibrationCache"]
        HARDWARE_INFO["HardwareInformationInspection"]
    end

    subgraph "Code_Entity_Space"
        CACHED_DEV["mineru.model.runtime.onnx_device.cached_onnx_device"]
        INSPECT_REC["mineru.model.runtime.onnx_calibration_cache.inspect_calibration_record"]
        RENDER_PROBE_API["mineru.kit.commands.hardware._render_runtime_probe"]
        CUDA_EMPTY["torch.cuda.empty_cache"]
    end

    CACHE_CLEAN --> CUDA_EMPTY
    ONNX_CALIB_CACHE --> INSPECT_REC
    HARDWARE_INFO --> RENDER_PROBE_API
    RENDER_PROBE_API --> CACHED_DEV
    CACHED_DEV --> INSPECT_REC
```
Sources: [mineru/kit/commands/hardware.py:79-148](), [mineru/model/runtime/onnx_device.py:44-57](), [mineru/model/runtime/onnx_calibration_cache.py:1-1]()

---

# Page: Development, Testing & Release

# Development, Testing & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/bug_report_zh.yml](.github/ISSUE_TEMPLATE/bug_report_zh.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/mkdocs.yml](.github/workflows/mkdocs.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [docs/en/usage/sdk_api.md](docs/en/usage/sdk_api.md)
- [docs/next/README.md](docs/next/README.md)
- [docs/next/code-map.md](docs/next/code-map.md)
- [docs/next/decisions/0003-parse-request-wait-batches.md](docs/next/decisions/0003-parse-request-wait-batches.md)
- [docs/next/decisions/0004-doclib-http-api-resources.md](docs/next/decisions/0004-doclib-http-api-resources.md)
- [docs/next/decisions/0013-doc-content-progressive-reading.md](docs/next/decisions/0013-doc-content-progressive-reading.md)
- [docs/next/invariants.md](docs/next/invariants.md)
- [docs/next/pitfalls.md](docs/next/pitfalls.md)
- [docs/zh/usage/sdk_api.md](docs/zh/usage/sdk_api.md)
- [scripts/ci/changes.py](scripts/ci/changes.py)
- [scripts/sync_issue_template_version.py](scripts/sync_issue_template_version.py)
- [tests/ci/test_checks.py](tests/ci/test_checks.py)
- [tests/ci/test_issue_template_release_sync.py](tests/ci/test_issue_template_release_sync.py)

</details>



This page provides an overview of contributor-facing infrastructure in MinerU 4.x, covering the test suites, continuous integration and validation scripts, CI/CD pipelines, release automation, and the documentation site.

As a PARENT page, this section introduces the overarching development infrastructure. For comprehensive technical details, see the respective child pages:
- [Test Suite & Benchmarks](#7.1) — Layout of `tests/unittest`, conftest fixtures, benchmark scripts, and validation utilities.
- [CI/CD & Release Pipeline](#7.2) — GitHub Actions workflows, tag-based versioning, issue-template version synchronization, and PyPI publishing.
- [Documentation System & Design Notes](#7.3) — MkDocs site structure, `docs/next` specifications, ADRs, and design documents.

---

## Testing Strategy & Coverage Infrastructure

MinerU employs a multi-layered testing framework ranging from unit tests under `tests/unittest` to CLI integration checks, linting, and change-based classification [.github/workflows/cli.yml:1-112](). The CI execution environment uses `uv` for dependency installation and enforces checks via `pytest` and `ruff` [.github/workflows/cli.yml:42-71](). Change detection scripts optimize CI workloads by classifying modified paths through `scripts/ci/changes.py` [.github/workflows/cli.yml:22-40](), [scripts/ci/changes.py:13-32]().

Test execution bridges natural language workflows to concrete code entities and execution entrypoints via GitHub Actions configurations.

### Diagram: Change Detection and Test Execution Pipeline
```mermaid
graph TD
    A["GitHubWorkflowEvent"] -->|"invokesChanges"| B["scripts/ci/changes.py::classify_paths"]
    B -->|"outputsCodeFlag"| C[".github/workflows/cli.yml::changes"]
    C -->|"triggersLint"| D[".github/workflows/cli.yml::lint"]
    C -->|"triggersCliTest"| E[".github/workflows/cli.yml::cli-test"]
    E -->|"runsPytest"| F["tests/unittest/"]
    E -->|"runsContractTests"| G["tests/unittest/test_parser_api_contract.py"]
```
Sources: [.github/workflows/cli.yml:22-71](), [scripts/ci/changes.py:13-32]()

For a detailed breakdown of test categories, benchmark utilities, and conftest fixtures, see [Test Suite & Benchmarks](#7.1).

Sources: [.github/workflows/cli.yml:22-71](), [scripts/ci/changes.py:13-32]()

---

## CI/CD Workflows, Version Synchronization & Release Pipeline

The project utilizes GitHub Actions workflows (`cli.yml`, `python-package.yml`, and `mkdocs.yml`) to automate testing, build validation, documentation deployment, and package publication [.github/workflows/cli.yml:1-10](), [.github/workflows/python-package.yml:1-15](). Following a release, the automation synchronizes recent stable release versions into bug report templates via `scripts/sync_issue_template_version.py` [.github/workflows/python-package.yml:165-214](), [scripts/sync_issue_template_version.py:6-40](). This script reads published wheel metadata and GitHub release history to update the `software_version` dropdown in `bug_report.yml` and `bug_report_zh.yml` [.github/ISSUE_TEMPLATE/bug_report.yml:77-86](), [.github/ISSUE_TEMPLATE/bug_report_zh.yml:76-85](), [scripts/sync_issue_template_version.py:42-62](), [scripts/sync_issue_template_version.py:65-94]().

This validation pipeline connects release tagging directly to metadata verification and issue template version syncing across configurations.

### Diagram: Release Synchronization and Packaging Pipeline
```mermaid
graph TD
    A["TagPushEvent"] -->|"triggersRelease"| B[".github/workflows/python-package.yml::publish"]
    B -->|"publishesToPyPI"| C["PyPI"]
    B -->|"triggersSyncJob"| D[".github/workflows/python-package.yml::sync-issue-template"]
    D -->|"invokesSyncScript"| E["scripts/sync_issue_template_version.py::main"]
    E -->|"readsWheelVersion"| F["scripts/sync_issue_template_version.py::read_wheel_version"]
    E -->|"readsReleaseHistory"| G["scripts/sync_issue_template_version.py::read_release_versions"]
    E -->|"updatesTemplates"| H[".github/ISSUE_TEMPLATE/bug_report.yml"]
    E -->|"updatesZhTemplate"| I[".github/ISSUE_TEMPLATE/bug_report_zh.yml"]
```
Sources: [.github/workflows/python-package.yml:130-214](), [scripts/sync_issue_template_version.py:6-40](), [scripts/sync_issue_template_version.py:42-62](), [scripts/sync_issue_template_version.py:65-94](), [.github/ISSUE_TEMPLATE/bug_report.yml:77-86](), [.github/ISSUE_TEMPLATE/bug_report_zh.yml:76-85]()

For details on the full release pipeline, cross-version installation matrices, and PyPI publishing, see [CI/CD & Release Pipeline](#7.2).

Sources: [.github/workflows/python-package.yml:130-214](), [scripts/sync_issue_template_version.py:6-40]()

---

## Documentation System & Design Specifications

Documentation is powered by MkDocs (configured in `mkdocs.yml`) and maintained across English and Chinese directories (`docs/en` and `docs/zh`) [docs/next/README.md:1-19](). Architectural invariants, future plans, code maps, and design decisions (ADRs) are systematically organized under `docs/next/` [docs/next/README.md:1-19](), [docs/next/code-map.md:1-26](), [docs/next/invariants.md:1-39](), [docs/next/pitfalls.md:1-37]().

Development rules and module boundaries are explicitly codified to guide contributors and programmatic agents, preventing common integration traps and ensuring adherence to core system invariants [docs/next/invariants.md:1-39](), [docs/next/pitfalls.md:1-37](). For instance, `docs/next/pitfalls.md` outlines common implementation boundaries such as differing default tiers for various entry points, the separation of product tiers from model backends, and strict adherence to schema 2.0 for `ParseResult` and HTTP/ZIP outputs [docs/next/pitfalls.md:5-22]().

### Diagram: Documentation and Specification Architecture
```mermaid
graph TD
    A["DocumentationRoot"] -->|"configuredBy"| B["mkdocs.yml"]
    B -->|"checkedBy"| C[".github/workflows/mkdocs.yml::docs-build-check"]
    A -->|"containsSpecs"| D["docs/next/README.md"]
    D -->|"mapsModules"| E["docs/next/code-map.md"]
    D -->|"enforcesInvariants"| F["docs/next/invariants.md"]
    D -->|"documentsPitfalls"| G["docs/next/pitfalls.md"]
```
Sources: [.github/workflows/mkdocs.yml:1-60](), [docs/next/README.md:1-19](), [docs/next/code-map.md:1-26](), [docs/next/invariants.md:1-39](), [docs/next/pitfalls.md:1-37]()

For details on site architecture, `docs/next` specifications, and ADR workflows, see [Documentation System & Design Notes](#7.3).

Sources: [.github/workflows/mkdocs.yml:1-60](), [docs/next/README.md:1-19](), [docs/next/code-map.md:1-26](), [docs/next/invariants.md:1-39](), [docs/next/pitfalls.md:1-37]()

---

# Page: Test Suite & Benchmarks

# Test Suite & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mineru/doclib/services/parse_policy.py](mineru/doclib/services/parse_policy.py)
- [mineru/resources/gradio_page_control.js](mineru/resources/gradio_page_control.js)
- [mineru/resources/gradio_page_range_model.js](mineru/resources/gradio_page_range_model.js)
- [tests/benchmarks/README.md](tests/benchmarks/README.md)
- [tests/benchmarks/pdf_cpu_gaps.py](tests/benchmarks/pdf_cpu_gaps.py)
- [tests/browser/gradio_page_range_checks.js](tests/browser/gradio_page_range_checks.js)
- [tests/browser/gradio_tier_checks.js](tests/browser/gradio_tier_checks.js)
- [tests/browser/gradio_tier_release_checks.js](tests/browser/gradio_tier_release_checks.js)
- [tests/unittest/doclib_test_utils.py](tests/unittest/doclib_test_utils.py)
- [tests/unittest/test_cli_parse_full_document.py](tests/unittest/test_cli_parse_full_document.py)
- [tests/unittest/test_doclib_architecture.py](tests/unittest/test_doclib_architecture.py)
- [tests/unittest/test_doclib_ingest_service.py](tests/unittest/test_doclib_ingest_service.py)
- [tests/unittest/test_doclib_legacy_page_ranges.py](tests/unittest/test_doclib_legacy_page_ranges.py)
- [tests/unittest/test_doclib_managed_tier_transition.py](tests/unittest/test_doclib_managed_tier_transition.py)
- [tests/unittest/test_kit_gradio_page_control.cjs](tests/unittest/test_kit_gradio_page_control.cjs)
- [tests/unittest/test_pdf_cpu_reuse.py](tests/unittest/test_pdf_cpu_reuse.py)
- [tools/analyze_det_cpu.py](tools/analyze_det_cpu.py)
- [tools/analyze_det_fusion.py](tools/analyze_det_fusion.py)
- [tools/analyze_det_microbatch.py](tools/analyze_det_microbatch.py)
- [tools/analyze_det_nnpack.py](tools/analyze_det_nnpack.py)
- [tools/analyze_det_shapes.py](tools/analyze_det_shapes.py)
- [tools/analyze_det_single.py](tools/analyze_det_single.py)
- [tools/analyze_det_spatial.py](tools/analyze_det_spatial.py)
- [tools/analyze_mps_det_service.py](tools/analyze_mps_det_service.py)
- [tools/benchmark_basic_nnpack.py](tools/benchmark_basic_nnpack.py)
- [tools/benchmark_det_corpus.py](tools/benchmark_det_corpus.py)
- [tools/benchmark_mps_det_service.py](tools/benchmark_mps_det_service.py)
- [tools/benchmark_torch_cpu_threads.py](tools/benchmark_torch_cpu_threads.py)

</details>



The MinerU test suite provides a comprehensive framework for validating document parsing accuracy, doclib stateful APIs, CLI interfaces, ONNX/PyTorch model behavior, memory management, and performance characteristics. The infrastructure spans unit tests under `tests/unittest/`, browser/Gradio JS verification under `.cjs` test scripts and Playwright scripts (`tests/browser/`), benchmark harnesses under `tests/benchmarks/`, validation scripts and profiling utilities under `tools/` and `scripts/`, and global pytest configuration fixtures in `tests/conftest.py`.

Sources: [tests/conftest.py:1-37](), [tests/benchmarks/README.md:1-37](), [tests/unittest/test_doclib_telemetry_core.py:1-183]()

---

## `tests/unittest` Layout & Test Subsystems

The unit test suite is organized into functional domains under `tests/unittest/`, covering interface contracts, telemetry, logging, API parsing, routing, stateful doclib transitions, browser-side Gradio i18n/UI logic, and CPU reuse/zero-copy memory boundaries.

### Interface & Contract Validation
Contract tests ensure that abstract base classes, synchronous interfaces, and asynchronous server implementations maintain strict type parity, architectural boundaries, and route alignment.
- `tests/unittest/test_doclib_interface_contract.py` verifies that `DoclibInterface` and `AsyncDoclibInterface` declare identical abstract methods, and that `DoclibServer` and `DoclibClient` correctly expose route metadata for FastAPI endpoints [tests/unittest/test_doclib_interface_contract.py:68-150]().
- `tests/unittest/test_backend_architecture.py` enforces architectural constraints such as copyright headers [tests/unittest/test_backend_architecture.py:125-137](), presence of Chinese docstrings for new first-party definitions [tests/unittest/test_backend_architecture.py:139-151](), use of relative imports within MinerU [tests/unittest/test_backend_architecture.py:154-170](), and one-way layer dependencies between `utils`, `model`, `backend`, and `render` [tests/unittest/test_backend_architecture.py:173-183]().
- `tests/unittest/test_docvortex_import_boundary.py` ensures that MinerU only consumes the declared public API of DocVortex, preventing direct access to internal modules and enforcing layer separation [tests/unittest/test_docvortex_import_boundary.py:75-84]().

Sources: [tests/unittest/test_doclib_interface_contract.py:1-182](), [tests/unittest/test_backend_architecture.py:1-312](), [tests/unittest/test_docvortex_import_boundary.py:1-107]()

### Stateful Doclib & Managed Tier Transitions
- `tests/unittest/test_doclib_managed_tier_transition.py` validates background parse server health checks (`ParseServerHealthCheck`) and managed process state transitions [tests/unittest/test_doclib_managed_tier_transition.py:21-64](). It ensures that configuration API updates to `parse_server.local.managed_tier` correctly invalidate old tiers before returning [tests/unittest/test_doclib_managed_tier_transition.py:93-127](), preserve local probes during unaffected config changes [tests/unittest/test_doclib_managed_tier_transition.py:129-146](), and clear stale local probe states when enabling managed mode [tests/unittest/test_doclib_managed_tier_transition.py:148-157]().
- `tests/unittest/test_cli_parse_full_document.py` verifies full-document parse workflows via a testing harness (`_DoclibHarness`) that links temporary SQLite databases and asynchronous parse services to CLI commands [tests/unittest/test_cli_parse_full_document.py:47-90](), ensuring multi-section documents are processed without truncation [tests/unittest/test_cli_parse_full_document.py:173-189]().

Sources: [tests/unittest/test_doclib_managed_tier_transition.py:1-157](), [tests/unittest/test_cli_parse_full_document.py:1-189]()

### PDF CPU Reuse, OCR Zero-Copy & Model Subsystems
- `tests/unittest/test_pdf_cpu_reuse.py` tests character/vector geometry extraction and verification. It validates that native text extraction (`PDFPage.get_chars_with_geometry`) and orientation/table recovery (`tables._resolve_txt_table_orientations`, `tables._apply_native_txt_table_priority`) share single-pass geometries [tests/unittest/test_pdf_cpu_reuse.py:29-61](). It also verifies that OCR image cutting (`results.get_ocr_result_list`) avoids copying full array buffers when recognition is active or unnecessary [tests/unittest/test_pdf_cpu_reuse.py:120-152]().
- `tests/unittest/test_onnx_model_stack.py` validates model repository registries for different tiers (`basic`, `standard`) and backends (`torch`, `onnx`).
- `tests/unittest/test_process_heap_memory.py` covers optional CPU heap memory recovery via `trim_process_heap()`.

Sources: [tests/unittest/test_pdf_cpu_reuse.py:1-152](), [tests/unittest/test_onnx_model_stack.py:1-153](), [tests/unittest/test_process_heap_memory.py:15-104]()

### Browser `.cjs`, Playwright UI & Page Range Tests
- `tests/unittest/test_kit_gradio_page_control.cjs` runs browser-side JavaScript controller validations inside Node.js `vm` contexts [tests/unittest/test_kit_gradio_page_control.cjs:1-61](), verifying pointer capture, pointer drag calculations, and boundary constraints defined in `mineru/resources/gradio_page_control.js` and `mineru/resources/gradio_page_range_model.js`.
- `tests/browser/gradio_tier_checks.js`, `tests/browser/gradio_tier_release_checks.js`, and `tests/browser/gradio_page_range_checks.js` execute via `playwright-cli` to test live UI responsiveness, tier caps, touch/mouse pointer release sequences, and layout constraints [tests/browser/gradio_tier_checks.js:1-62](), [tests/browser/gradio_tier_release_checks.js:1-33](), [tests/browser/gradio_page_range_checks.js:1-36]().

Sources: [tests/unittest/test_kit_gradio_page_control.cjs:1-100](), [tests/browser/gradio_tier_checks.js:1-62](), [tests/browser/gradio_tier_release_checks.js:1-33](), [tests/browser/gradio_page_range_checks.js:1-36]()

Title: "Test Subsystem Mapping to Code Entities"
```mermaid
graph TD
    subgraph "Test_Space"
        T_CONTRACT["test_doclib_interface_contract.py"]
        T_TRANS["test_doclib_managed_tier_transition.py"]
        T_CLI_DOC["test_cli_parse_full_document.py"]
        T_CPU_REUSE["test_pdf_cpu_reuse.py"]
        T_CJS_CTRL["test_kit_gradio_page_control.cjs"]
        T_PLAYWRIGHT["gradio_tier_checks.js"]
    end

    subgraph "Code_Entity_Space"
        INTF["mineru.doclib.base.DoclibInterface"]
        HEALTH_CHK["mineru.doclib.background.parse_server_health.ParseServerHealthCheck"]
        DOCLIB_HARNESS["_DoclibHarness"]
        TABLE_PRIORITY["mineru.backend.analysis.pdf.tables._apply_native_txt_table_priority"]
        OCR_RESULTS["mineru.model.ocr.results.get_ocr_result_list"]
        PAGE_CTRL_JS["mineru.resources.gradio_page_control.js"]
        TIER_CAPSULE["mineru-tier-capsule"]
    end

    T_CONTRACT -->|"validates"| INTF
    T_TRANS -->|"tests state machine in"| HEALTH_CHK
    T_CLI_DOC -->|"drives simulation via"| DOCLIB_HARNESS
    T_CPU_REUSE -->|"tests geometry sharing in"| TABLE_PRIORITY
    T_CPU_REUSE -->|"tests zero-copy in"| OCR_RESULTS
    T_CJS_CTRL -->|"executes script logic in"| PAGE_CTRL_JS
    T_PLAYWRIGHT -->|"drives DOM element"| TIER_CAPSULE
```
Sources: [tests/unittest/test_doclib_interface_contract.py:68-150](), [tests/unittest/test_doclib_managed_tier_transition.py:21-64](), [tests/unittest/test_cli_parse_full_document.py:47-90](), [tests/unittest/test_pdf_cpu_reuse.py:49-61](), [tests/unittest/test_pdf_cpu_reuse.py:120-128](), [tests/unittest/test_kit_gradio_page_control.cjs:1-10](), [tests/browser/gradio_tier_checks.js:1-8]()

---

## Conftest Fixtures & Global Environment Isolation

The central test configuration file `tests/conftest.py` ensures test reproducibility and isolates tests from external environment variations.

- **CLI Language Pinning**: Sets `os.environ["MINERU_LANG"] = "en"` during import time and provides an autouse fixture `pin_cli_language()` to reset the i18n language cache before every test [tests/conftest.py:10-26]().
- **Terminal Force Disable**: Sets `_TYPER_FORCE_DISABLE_TERMINAL = "1"` to prevent Typer and Rich from emitting ANSI color styles in CI environments [tests/conftest.py:14-17]().
- **LLM Configuration Isolation**: Defines `isolate_optional_llm_configuration()` as an autouse fixture that disables optional AI enhancement features (`title_leveling`, `cross_page_table_cell_merge`) for standard unit tests unless explicitly marked with `remote` or `full_stack` [tests/conftest.py:28-37]().

Sources: [tests/conftest.py:1-37]()

---

## Benchmarks & Performance Gaps (`tests/benchmarks/`)

The `tests/benchmarks/` directory contains tools to measure CPU execution timings, model initialization overheads, and inter-stage performance gaps.

### PDF CPU Gaps Benchmark
`tests/benchmarks/pdf_cpu_gaps.py` measures execution durations across parsing stages:
- **Gap 1 (`gap1`)**: Time elapsed from the completion of layout detection (`layout`) to the entry of the VLM call (`vlm`) [tests/benchmarks/README.md:11-14]().
- **Gap 2 (`gap2`)**: Time elapsed from OCR detection completion (`det_end`) to text line recognition (`rec_start`) [tests/benchmarks/README.md:14-16]().
- **Tape Recording & Replay**: Supports recording model outputs and layout extractions to a compressed pickle tape (`--tape`) for offline deterministic replay [tests/benchmarks/README.md:17-30](), utilizing `_input_digest()` for stable fingerprinting [tests/benchmarks/pdf_cpu_gaps.py:28-54]().

Sources: [tests/benchmarks/README.md:1-37](), [tests/benchmarks/pdf_cpu_gaps.py:1-162]()

### Torch CPU Threads Benchmark
`tools/benchmark_torch_cpu_threads.py` benchmarks the impact of PyTorch CPU thread configurations on parsing performance. It measures thread counts, resident set size (RSS) memory usage, and elapsed execution time under varying concurrency levels.
- **`parse_once`**: Executes a single parse operation using `mineru.parser.parse` and returns SHA256 hashes of Markdown and structured content [tools/benchmark_torch_cpu_threads.py:19-28]().
- **`measure_round`**: Creates new worker threads per round, sampling process thread counts and RSS memory to capture peak values across concurrent executions [tools/benchmark_torch_cpu_threads.py:31-63]().
- **`main`**: Orchestrates environment setup (e.g., `MINERU_DEVICE_MODE=cpu`, `small_backend="torch"`), warmup execution, and multi-round concurrency measurements [tools/benchmark_torch_cpu_threads.py:66-110]().

Sources: [tools/benchmark_torch_cpu_threads.py:1-114]()

Title: "Benchmark and Validation Flow"
```mermaid
graph TD
    subgraph "Benchmark_Execution"
        BENCH_SCRIPT["tools/benchmark_torch_cpu_threads.py"]
        GAPS_SCRIPT["tests/benchmarks/pdf_cpu_gaps.py"]
        PARSE_API["mineru.parser.parse"]
        HYBRID_MODEL["mineru.model.runtime.hybrid.HybridLocalModelContextSingleton"]
    end

    subgraph "Code_Entity_Space"
        PSUTIL_PROC["psutil.Process"]
        THREAD_POOL["concurrent.futures.ThreadPoolExecutor"]
        TAPE_FILE["Compressed Pickle Tape (.pkl.gz)"]
    end

    BENCH_SCRIPT -->|"invokes"| PARSE_API
    BENCH_SCRIPT -->|"samples RSS/threads via"| PSUTIL_PROC
    BENCH_SCRIPT -->|"executes concurrently via"| THREAD_POOL
    GAPS_SCRIPT -->|"initializes model via"| HYBRID_MODEL
    GAPS_SCRIPT -->|"reads/writes"| TAPE_FILE
```
Sources: [tools/benchmark_torch_cpu_threads.py:21-49](), [tests/benchmarks/pdf_cpu_gaps.py:91-131](), [tests/benchmarks/pdf_cpu_gaps.py:157-158]()

---

## Validation & Benchmarking Utilities (`tools/` & `scripts/`)

Validation and profiling utilities assist developers in auditing protocol boundaries, transformers compatibility, Conv-BN fusion optimization, and cross-package behavior.

- `tools/validate_docvortex_boundary.py` captures and compares outputs from both `mineru` and `docvortex` libraries across output formats.
- `tools/analyze_det_single.py`, `tools/analyze_det_cpu.py`, `tools/analyze_det_shapes.py`, and `tools/benchmark_mps_det_service.py` provide isolated regression and performance profiling harnesses for OCR text detection (`predict_det.py`), evaluating Conv-BN fusion efficiency, tensor shape bucket padding, and memory footprints under CPU and MPS backends [tools/analyze_det_single.py:28-74](), [tools/analyze_det_cpu.py:21-118](), [tools/analyze_det_shapes.py:27-46](), [tools/benchmark_mps_det_service.py:43-143]().
- `scripts/check_transformers5_dependencies.py` checks Python version declarations, platform-specific wheel dependencies, and binary coverage against transformers 5 migrations without installing heavy GPU engines.
- `tests/clean_coverage.py` removes coverage-related artifacts (`htmlcov/`) before running test sweeps.

Sources: [tools/validate_docvortex_boundary.py:1-97](), [tools/analyze_det_single.py:28-74](), [tools/analyze_det_cpu.py:21-118](), [tools/analyze_det_shapes.py:27-46](), [tools/benchmark_mps_det_service.py:43-143](), [tests/clean_coverage.py:1-26]()

---

# Page: CI/CD & Release Pipeline

# CI/CD & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/bug_report_zh.yml](.github/ISSUE_TEMPLATE/bug_report_zh.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/mkdocs.yml](.github/workflows/mkdocs.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [LICENSE.md](LICENSE.md)
- [docs/en/reference/changelog.md](docs/en/reference/changelog.md)
- [docs/en/usage/sdk_api.md](docs/en/usage/sdk_api.md)
- [docs/zh/reference/changelog.md](docs/zh/reference/changelog.md)
- [docs/zh/usage/sdk_api.md](docs/zh/usage/sdk_api.md)
- [mineru/version.py](mineru/version.py)
- [scripts/ci/changes.py](scripts/ci/changes.py)
- [scripts/sync_issue_template_version.py](scripts/sync_issue_template_version.py)
- [tests/ci/test_checks.py](tests/ci/test_checks.py)
- [tests/ci/test_issue_template_release_sync.py](tests/ci/test_issue_template_release_sync.py)

</details>



This page documents the Continuous Integration, Continuous Delivery (CI/CD), version synchronization, documentation compilation, issue-template automated sync, legal compliance, and packaging workflows for MinerU. The pipeline is powered by GitHub Actions workflows located in `.github/workflows/`, automating dependency matrix checks, linting, test execution with coverage tooling, release provenance validation, documentation deployment, and PyPI publishing.

---

## 1. GitHub Actions Workflows & Change Detection

The CI infrastructure uses granular workflows to isolate test suites and avoid unnecessary compute overhead. Change detection is managed by `scripts/ci/changes.py` via `classify_paths()` and `changed_paths()` to determine whether code, issue templates, or documentation have changed `[.github/workflows/cli.yml:22-41]`, `[.github/workflows/mkdocs.yml:32-36]`, `[scripts/ci/changes.py:13-31]()`.

*   **`mineru-cli-test` (`[.github/workflows/cli.yml:1-214]()`)**: Triggered on pushes and pull requests to `master` and `dev` branches `[.github/workflows/cli.yml:3-10]()`. It includes `changes`, `lint`, `cli-test` (running across Ubuntu, Windows, macOS and Python 3.11–3.14), and `torch-test` jobs `[.github/workflows/cli.yml:21-175]()`. Coverage metrics are collected on Python 3.12 Linux runs via `--cov=mineru`, outputting to `build/ci/coverage.xml` with a strict minimum threshold (`--cov-fail-under=58`) `[.github/workflows/cli.yml:107-110]()`.
*   **`Python package` (`[.github/workflows/python-package.yml:1-222]()`)**: Triggered on `*released` tags or workflow dispatch `[.github/workflows/python-package.yml:3-8]()`. It handles release source validation, test regression verification, wheel building, twine metadata checks, PyPI publishing, and automated issue template version synchronization.
*   **`Docs` (`[.github/workflows/mkdocs.yml:1-94]()`)**: Triggered on documentation and codebase updates to compile and validate the MkDocs documentation site with strict checking `[.github/workflows/mkdocs.yml:3-6]`, `[.github/workflows/mkdocs.yml:44-48]()`.

Title: "CI Workflow and Code Change Detection Flow"
```mermaid
graph TD
    Trigger[""Push / Pull Request Event""] -->|"Payload"| ChangedPaths[""scripts/ci/changes.py:changed_paths()""]
    ChangedPaths -->|"File paths"| Classify[""scripts/ci/changes.py:classify_paths()""]
    Classify -->|"code == true"| LintJob[""cli.yml:lint (ruff, compileall)""]
    Classify -->|"code == true"| CliTest[""cli.yml:cli-test (pytest -m not torch)""]
    Classify -->|"code == true"| TorchTest[""cli.yml:torch-test (cpu torch)""]
    CliTest -->|"Python 3.12 Linux"| Cov[""pytest --cov=mineru --cov-report=xml --cov-fail-under=58""]
```
Sources: `[.github/workflows/cli.yml:1-215]`, `[.github/workflows/python-package.yml:1-223]`, `[.github/workflows/mkdocs.yml:1-95]`, `[scripts/ci/changes.py:1-70]`

---

## 2. Tag-Based Versioning & PyPI Publishing Pipeline

The release pipeline is governed by `[.github/workflows/python-package.yml:1-222]()`. It ensures cryptographic provenance, source validation against git tags, strict metadata verification, and secure publishing via OIDC.

*   **`validate-source`**: Executes `scripts/ci/check_release.py` to verify that the release tag matches the repository commit state and version metadata before spawning test and build matrices `[.github/workflows/python-package.yml:19-36]()`.
*   **`build`**: Compiles wheel packages via `python -m build --wheel`, validates metadata using `twine check --strict`, and generates a release provenance artifact (`build/release.json`) `[.github/workflows/python-package.yml:77-129]()`.
*   **`publish`**: Automatically triggered on `opendatalab/MinerU` when a tag starting with `refs/tags/` is pushed. It uploads artifacts to GitHub Releases via `softprops/action-gh-release` and publishes to PyPI using `pypa/gh-action-pypi-publish` with `id-token: write` permissions `[.github/workflows/python-package.yml:130-164]()`.

Title: "Release Pipeline and Provenance Verification"
```mermaid
graph TD
    Tag[""Tag Push *released""] -->|"GITHUB_REF"| Val[""check_release.py:source_version()""]
    Val -->|"verify_wheel()"| Test[""python-package.yml:tests""]
    Test --> Build[""python-package.yml:build""]
    Build -->|"python -m build --wheel"| Twine[""twine check --strict""]
    Twine --> Provenance[""build/release.json""]
    Provenance --> Publish[""python-package.yml:publish""]
    Publish -->|"action-gh-release"| GH[""GitHub Release""]
    Publish -->|"gh-action-pypi-publish"| PyPI[""PyPI Registry""]
```
Sources: `[.github/workflows/python-package.yml:1-223]`, `[tests/ci/test_checks.py:126-154]`

---

## 3. Issue-Template Version Synchronization

To keep bug report forms updated with recent stable versions, the release pipeline includes a synchronization step implemented in `scripts/sync_issue_template_version.py` and tested via `tests/ci/test_issue_template_release_sync.py` `[.github/workflows/python-package.yml:165-223]`, `[scripts/sync_issue_template_version.py:1-234]`, `[tests/ci/test_issue_template_release_sync.py:1-640]`.

*   **`read_wheel_version()`**: Inspects the built wheel distribution's `.dist-info/METADATA` file using standard library `ZipFile` and `email.parser` to extract the exact package version without installing or importing MinerU `[scripts/sync_issue_template_version.py:42-62]()`.
*   **`read_release_versions()`**: Parses GitHub release history JSON records, filtering out drafts, prereleases, and invalid tags, sorting remaining semantic versions in descending order `[scripts/sync_issue_template_version.py:65-94]()`.
*   **Markdown Marker Region**: Both English (`.github/ISSUE_TEMPLATE/bug_report.yml`) and Chinese (`.github/ISSUE_TEMPLATE/bug_report_zh.yml`) bug report forms enclose their version option lists between `# BEGIN MINERU_RECENT_RELEASES` and `# END MINERU_RECENT_RELEASES` markers `[.github/ISSUE_TEMPLATE/bug_report.yml:77-86]`, `[.github/ISSUE_TEMPLATE/bug_report_zh.yml:76-85]`, `[scripts/sync_issue_template_version.py:32-37]()`.
*   **`sync-issue-template` Job**: After a successful PyPI publish, this job checks out the default branch, queries the GitHub REST API for recent releases, runs `scripts/sync_issue_template_version.py`, and commits updated issue templates back to the repository `[.github/workflows/python-package.yml:165-222]()`.

Title: "Issue Template Version Synchronization Architecture"
```mermaid
graph TD
    Pub[""Publish Job Success""] --> Checkout[""Checkout Default Branch""]
    Checkout --> ReadWheel[""scripts/sync_issue_template_version.py:read_wheel_version()""]
    Checkout --> ReadRel[""scripts/sync_issue_template_version.py:read_release_versions()""]
    ReadWheel & ReadRel --> Sync[""scripts/sync_issue_template_version.py:sync_template_versions()""]
    Sync --> ParseYAML[""YAML Parse & Marker Update""]
    ParseYAML --> Commit[""Commit bug_report.yml & bug_report_zh.yml""]
```
Sources: `[.github/workflows/python-package.yml:165-223]`, `[scripts/sync_issue_template_version.py:1-234]`, `[tests/ci/test_issue_template_release_sync.py:1-640]`, `[.github/ISSUE_TEMPLATE/bug_report.yml:1-125]`, `[.github/ISSUE_TEMPLATE/bug_report_zh.yml:1-124]`

---

## 4. Documentation Build & Verification Pipeline

Documentation generation, link checking, and deployment are orchestrated by `[.github/workflows/mkdocs.yml:1-94]()`.

*   **`docs-build-check`**: Triggers on pushes and pull requests across `master`, `dev`, and `next` branches `[.github/workflows/mkdocs.yml:3-7]()`. It evaluates change sets using `scripts/ci/changes.py` `[.github/workflows/mkdocs.yml:32-34]()`, installs dependencies from `docs/requirements.txt` `[.github/workflows/mkdocs.yml:43]()`, and executes `python -m mkdocs build --strict` followed by site checks via `docs/_hooks/check_site.py` `[.github/workflows/mkdocs.yml:47-48]()`.
*   **`docs-publish`**: Publishes verified site artifacts to GitHub Pages using `ghp-import` when changes merge into the `master` branch of `opendatalab/MinerU`, enforcing the presence of `RELEASE_TOKEN` `[.github/workflows/mkdocs.yml:61-94]()`.

Sources: `[.github/workflows/mkdocs.yml:1-95]`, `[scripts/ci/changes.py:1-70]`

---

## 5. Legal Compliance & Governance

### Contributor License Agreement (CLA)

Legal compliance for community contributions is enforced automatically by `[.github/workflows/cla.yml:1-43]()`.

*   **Triggers**: Listens to `issue_comment` (`types: [created]`) and `pull_request_target` (`types: [opened, closed, synchronize]`) `[.github/workflows/cla.yml:2-6]()`.
*   **CLA Assistant Action**: Integrates `contributor-assistant/github-action@v2.6.1` to verify signer status against `signatures/version1/cla.json` on the `cla` branch, referencing `MinerU_CLA.md` `[.github/workflows/cla.yml:21-31]()`.
*   **Allowlist**: Explicitly specifies repository maintainers and bots in `allowlist` to bypass manual verification comments `[.github/workflows/cla.yml:32]()`.

Sources: `[.github/workflows/cla.yml:1-43]`, `[LICENSE.md:1-58]`

---

# Page: Documentation System & Design Notes

# Documentation System & Design Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/logo.png](docs/images/logo.png)
- [docs/images/logo.svg](docs/images/logo.svg)
- [docs/next/README.md](docs/next/README.md)
- [docs/next/architecture.md](docs/next/architecture.md)
- [docs/next/cli/mineru-kit-parse.md](docs/next/cli/mineru-kit-parse.md)
- [docs/next/cli/mineru-parse.md](docs/next/cli/mineru-parse.md)
- [docs/next/code-map.md](docs/next/code-map.md)
- [docs/next/decisions/0003-parse-request-wait-batches.md](docs/next/decisions/0003-parse-request-wait-batches.md)
- [docs/next/decisions/0004-doclib-http-api-resources.md](docs/next/decisions/0004-doclib-http-api-resources.md)
- [docs/next/decisions/0013-doc-content-progressive-reading.md](docs/next/decisions/0013-doc-content-progressive-reading.md)
- [docs/next/decisions/0016-mineru-kit-parse-command.md](docs/next/decisions/0016-mineru-kit-parse-command.md)
- [docs/next/decisions/0027-doclib-visual-block-locators.md](docs/next/decisions/0027-doclib-visual-block-locators.md)
- [docs/next/decisions/README.md](docs/next/decisions/README.md)
- [docs/next/glossary.md](docs/next/glossary.md)
- [docs/next/invariants.md](docs/next/invariants.md)
- [docs/next/pitfalls.md](docs/next/pitfalls.md)
- [docs/next/sdk/parser.md](docs/next/sdk/parser.md)
- [docs/next/sdk/tiers-errors.md](docs/next/sdk/tiers-errors.md)
- [docs/next/workflows.md](docs/next/workflows.md)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This page covers the technical architecture and structure of the MinerU documentation system, including the MkDocs multi-language site setup (`docs/en`, `docs/zh`) [`mkdocs.yml:1-176`](), the `docs/next` specification set (`architecture.md`, `invariants.md`, `pitfalls.md`, `code-map.md`, and Architecture Decision Records under `decisions/`) [`docs/next/code-map.md:1-54`](), implementation plans, and the historical archive structure (`docs/archive/`) [`mkdocs.yml:7-11`]().

Sources: `mkdocs.yml:1-176`, `docs/next/code-map.md:1-54`, `docs/next/decisions/README.md:1-96`

## 1. MkDocs Site Structure & Localization

The documentation site is built using MkDocs with the Material theme (`mkdocs.yml`) and supports multi-language rendering via the `mkdocs-material` and `i18n` plugins [`mkdocs.yml:131-145`](). The site maintains separate directory structures for English (`docs/en`) and Chinese (`docs/zh`), with localized navigation translations [`mkdocs.yml:146-183`]().

The site configuration excludes internal draft directories such as `/archive/`, `/proposals/`, and `/_hooks/` from the search index while applying build hooks from `docs/_hooks/redirects.py` [`mkdocs.yml:7-15`](). Material theme features include content tabs, code annotations, copy buttons, search suggestions, navigation paths, and header tracking [`mkdocs.yml:50-64`]().

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language & Build Space"]
        MkDocsYml["mkdocs.yml"] --> I18nPlugin["i18n plugin (mkdocs.yml:133-145)"]
        I18nPlugin --> EnDocs["docs/en (English Locale)"]
        I18nPlugin --> ZhDocs["docs/zh (Chinese Locale)"]
        EnDocs --> MaterialTheme["material theme (mkdocs.yml:23-64)"]
        ZhDocs --> MaterialTheme
        MaterialTheme --> HtmlOutput["Static HTML Output"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        RedirectsScript["docs/_hooks/redirects.py"] --> ExcludeDocs["mkdocs.yml:7-11"]
    end
```
**Diagram: MkDocs Site Structure and Localization**
Sources: `mkdocs.yml:1-185`, `docs/_hooks/redirects.py:1-40`

Sources: `mkdocs.yml:1-185`, `docs/_hooks/redirects.py:1-40`

## 2. The `docs/next` Specification Set

The `docs/next` directory houses core architectural specifications, invariants, pitfalls, code maps, and architectural decision records (ADRs) for MinerU 4.x [`docs/next/README.md:1-19`](). These documents act as design contracts for contributors and programming agents.

### Core Specification Documents
- **Code Map**: Defined in `docs/next/code-map.md`, mapping console scripts, modules (`mineru/cli`, `mineru/doclib`, `mineru/parser`, `mineru/backend`, `mineru/model`), and primary execution chains [`docs/next/code-map.md:1-54`]().
- **Invariants**: Defined in `docs/next/invariants.md`, establishing strict non-negotiable boundaries such as local privacy guarantees, error code stability, and Middle JSON schema 2.0 conformance [`docs/next/invariants.md:1-40`]().
- **Pitfalls**: Defined in `docs/next/pitfalls.md`, detailing structural traps like different default tiers for different entry points, separation of product tiers and model backends, historical compatibility only at cache read boundaries, and error/cancellation handling across layers [`docs/next/pitfalls.md:1-38`]().
- **Workflows**: Defined in `docs/next/workflows.md`, tracing end-to-end user and agent operations from file watch, ingest, parsing, caching, compaction, to read-time rendering. This includes stateless local parsing (`mineru-kit parse`), HTTP parsing (`/v1/tasks`), synchronous wrappers (`file-parse`), WebUI, Doclib parsing and reading, and scan/watch/indexing [`docs/next/workflows.md:1-54`]().

```mermaid
graph TD
    subgraph Natural_Language_Specs["Natural Language Specs"]
        CodeMapDoc["docs/next/code-map.md"]
        InvariantsDoc["docs/next/invariants.md"]
        PitfallsDoc["docs/next/pitfalls.md"]
        WorkflowsDoc["docs/next/workflows.md"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        CliModule["mineru/cli/"]
        ParserModule["mineru/parser/"]
        DoclibModule["mineru/doclib/"]
        ConfigModule["mineru/config.py"]
        ErrorModule["mineru/errors.py"]
        DoclibClient["mineru/doclib/client.py"]
        DoclibServer["mineru/doclib/app.py"]
        IngestService["mineru/doclib/services/ingest_svc.py"]
        ParseQueueService["mineru/doclib/services/parse_queue_svc.py"]
        ParseExecutionService["mineru/doclib/services/parse_execution_svc.py"]
        ContentReadService["mineru/doclib/services/content_read_svc.py"]
        MinerUParser["mineru/parser/mineru_parser.py"]
        DocAnalyze["mineru/backend/analyze.py"]
        V1ApiServer["mineru/parser/api_server.py"]
        Router["mineru/kit/router/"]
        FileParse["mineru/kit/file_parse/"]
    end

    CodeMapDoc --> CliModule
    CodeMapDoc --> ParserModule
    CodeMapDoc --> DoclibModule
    InvariantsDoc --> DoclibModule
    PitfallsDoc --> ConfigModule
    PitfallsDoc --> ErrorModule

    WorkflowsDoc --> MinerUParser
    WorkflowsDoc --> DocAnalyze
    WorkflowsDoc --> V1ApiServer
    WorkflowsDoc --> Router
    WorkflowsDoc --> FileParse
    WorkflowsDoc --> DoclibClient
    WorkflowsDoc --> DoclibServer
    WorkflowsDoc --> IngestService
    WorkflowsDoc --> ParseQueueService
    WorkflowsDoc --> ParseExecutionService
    WorkflowsDoc --> ContentReadService
```
**Diagram: Specification Set to Code Entity Mapping**
Sources: `docs/next/code-map.md:1-54`, `docs/next/invariants.md:1-40`, `docs/next/pitfalls.md:1-38`, `docs/next/workflows.md:1-54`

Sources: `docs/next/code-map.md:1-54`, `docs/next/invariants.md:1-40`, `docs/next/pitfalls.md:1-38`, `docs/next/workflows.md:1-54`

## 3. Architecture Decision Records (ADRs)

The `docs/next/decisions/` directory tracks formal architectural decisions affecting long-term compatibility, module boundaries, data models, or persistent storage models [`docs/next/decisions/README.md:1-16`](). Each decision uses a numbered file format (e.g., `0001-json-output-formats.md`, `0002-force-vs-invalidate.md`, `0035-doclib-persistent-token.md`) [`docs/next/decisions/README.md:17-66`]().

Key accepted decisions include:
- **ADR-0001**: JSON Output Format naming conventions [`docs/next/decisions/README.md:31`]().
- **ADR-0002**: Force vs Invalidate cache semantic boundaries [`docs/next/decisions/README.md:32`]().
- **ADR-0016**: `mineru-kit parse` command design, specifying its stateless nature, input/output handling, and local/remote execution modes [`docs/next/decisions/0016-mineru-kit-parse-command.md:1-156`]().
- **ADR-0020**: Doclib Schema Stability Boundary [`docs/next/decisions/README.md:50`]().
- **ADR-0024**: File Type and Tier Normalization semantics, defining how different file types map to parsing tiers [`docs/next/decisions/README.md:54`]().
- **ADR-0035**: Doclib Persistent Local Token for authentication [`docs/next/decisions/README.md:65`]().

Sources: `docs/next/decisions/README.md:1-96`, `docs/next/decisions/0016-mineru-kit-parse-command.md:1-156`

## 4. Implementation Plans & Design Documents

The `docs/next` specifications and architecture notes outline step-by-step task distributions and execution flows across subsystems [`docs/next/architecture.md:1-51`]().

### Execution Data Flows
The parsing and reading pipelines connect user-facing commands directly to backend processing units.

The `mineru parse` command, designed for user or agent interaction, prioritizes readability and privacy [`docs/next/cli/mineru-parse.md:1-32`](). It integrates with the Doclib for caching and uses a default tier selection strategy for PDFs/images (Standard -> Basic) while normalizing other formats (OFD, EPUB, Office, HTML, MHTML, CSV, TSV) to `flash` mode [`docs/next/cli/mineru-parse.md:76-91`](). The command supports progressive reading with markers for long documents [`docs/next/cli/mineru-parse.md:96-119`]().

The `mineru-kit parse` command is a stateless parsing tool for batch processing and developer workflows [`docs/next/cli/mineru-kit-parse.md:1-16`](). It does not use the Doclib cache and supports single or multiple file inputs, with output to specified files or directories [`docs/next/cli/mineru-kit-parse.md:25-99`](). It supports both local and remote execution modes, with explicit `--remote` flag required for remote processing [`docs/next/cli/mineru-kit-parse.md:100-144`]().

```mermaid
graph TD
    subgraph User_Command_Space["Natural Language & CLI Commands"]
        MineruParseCmd["mineru parse <file>"]
        MineruKitParseCmd["mineru-kit parse <input...>"]
        ReadCmd["mineru read <locator>"]
    end

    subgraph Code_Execution_Space["Code Execution Space"]
        MineruParseCli["mineru/cli/commands/parse.py"]
        MineruKitParseCli["mineru/kit/commands/parse.py"]
        ReadCli["mineru/cli/commands/read.py"]

        DoclibClient["mineru/doclib/client.py"]
        DoclibServer["mineru/doclib/app.py"]
        IngestService["mineru/doclib/services/ingest_svc.py"]
        ParseQueueService["mineru/doclib/services/parse_queue_svc.py"]
        ParseExecutionService["mineru/doclib/services/parse_execution_svc.py"]
        ContentReadService["mineru/doclib/services/content_read_svc.py"]

        MinerUParser["mineru/parser/mineru_parser.py"]
        DocAnalyze["mineru/backend/analyze.py"]
        ParseResult["mineru/parser/base.py::ParseResult"]
    end

    MineruParseCmd --> MineruParseCli
    MineruParseCli --> DoclibClient
    DoclibClient --> DoclibServer
    DoclibServer --> IngestService
    DoclibServer --> ParseQueueService
    ParseQueueService --> ParseExecutionService
    ParseExecutionService --> MinerUParser
    MinerUParser --> DocAnalyze
    DocAnalyze --> ParseResult

    MineruKitParseCmd --> MineruKitParseCli
    MineruKitParseCli --> MinerUParser
    MinerUParser --> DocAnalyze
    DocAnalyze --> ParseResult

    ReadCmd --> ReadCli
    ReadCli --> DoclibClient
    DoclibClient --> DoclibServer
    DoclibServer --> ContentReadService
    ContentReadService --> ParseResult
```
**Diagram: Execution Data Flow and Code Mapping**
Sources: `docs/next/code-map.md:1-54`, `docs/next/cli/mineru-parse.md:1-177`, `docs/next/cli/mineru-kit-parse.md:1-156`

Sources: `docs/next/code-map.md:1-54`, `docs/next/cli/mineru-parse.md:1-177`, `docs/next/cli/mineru-kit-parse.md:1-156`

## 5. Historical Archive & Proposals

Historical materials, unadopted proposals, and third-party integration guides predating MinerU 4.x are preserved under `/archive/` [`mkdocs.yml:6-11`](). These are excluded from active search indices (`exclude_docs`) but remain in version control for reference [`mkdocs.yml:6-11`]().

Sources: `mkdocs.yml:6-11`

---

# Page: Ecosystem & Integrations

# Ecosystem & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/README.md](projects/README.md)
- [projects/README_zh-CN.md](projects/README_zh-CN.md)

</details>



MinerU is designed as an open and extensible platform, serving as the foundational document parsing layer for a broad ecosystem of AI applications. This ecosystem spans from high-level Retrieval-Augmented Generation (RAG) frameworks to agent platforms, developer plugins, and agent execution skills.

The primary goal of MinerU's integration strategy is to bridge the gap between complex unstructured documents (PDFs, images, Office files) and the structured Markdown/JSON formats required by Large Language Models (LLMs). Community contributions and ecosystem projects are tracked via the community resource repository [awesome-mineru](https://github.com/opendatalab/awesome-mineru), following the archival of the internal projects directory [projects/README.md:1-6](). For details on specific sub-topics, see child pages [RAG & Plugin Integrations](#8.1) and [Agent Skill & FAQ](#8.2).

**MinerU Integration Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ["RAG_Frameworks"] -- "Includes" --> ["RagFlow"]
        ["RAG_Frameworks"] -- "Includes" --> ["Dify"]
        ["Agent_Platforms"] -- "Includes" --> ["Coze"]
        ["Agent_Platforms"] -- "Includes" --> ["Cherry_Studio"]
    end

    subgraph "Code_Entity_Space"
        ["MCP_Server"] -- "Entry" --> ["mineru-mcp"]
        ["Web_API"] -- "Entry" --> ["mineru-api"]
        ["Core_Engine"] -- "API" --> ["do_parse"]
    end

    ["RAG_Frameworks"] -- "HTTP_POST" --> ["Web_API"]
    ["Agent_Platforms"] -- "stdio/SSE" --> ["MCP_Server"]
    ["MCP_Server"] -- "calls" --> ["Web_API"]
    ["Web_API"] -- "invokes" --> ["aio_do_parse"]
```
Sources: [projects/README.md:1-6]()

---

## 8.1 RAG & Plugin Integrations

MinerU is a preferred document parser for many RAG platforms and agent environments due to its high-quality Markdown output, which preserves complex layouts, tables, and mathematical formulas. Integrations range from native engine inclusions to Model Context Protocol (MCP) servers and marketplace plugins.

Key consumer platforms include RagFlow, Cherry Studio (using MCP integration), Dify, FastGPT, BISHENG, Coze, Sider, ModelWhale, and DataFlow. These integrations allow systems to ingest multi-format enterprise documentation seamlessly.

For details, see [RAG & Plugin Integrations](#8.1).

Sources: [projects/README.md:1-6]()

---

## 8.2 Agent Skill & FAQ

Agentic systems leverage MinerU through standardized contracts and command specifications. The agent skill specification defines tool commands, locators, error codes, and execution tier guidance for autonomous LLM agents interacting with MinerU services. 

Additionally, bundled demo assets and troubleshooting FAQ documentation help developers resolve common environment setup, model weights configuration, and parsing pipeline anomalies. As noted in the project repository guidelines, community resources are centralized via [awesome-mineru](https://github.com/opendatalab/awesome-mineru) [projects/README.md:1-6]().

For details, see [Agent Skill & FAQ](#8.2).

Sources: [projects/README.md:1-6]()

---

## Ecosystem Entity Mapping

This diagram bridges integration concepts to specific code entrypoints and API endpoints, mapping user-facing tools to underlying code identifiers.

**Ecosystem Entity Map**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["Dify_Workflow"]
        ["Coze_Bot"]
        ["RagFlow_Parser"]
        ["Cherry_Studio_MCP"]
    end

    subgraph "Code_Entity_Space"
        ["PARSE_FUNC"] -- "Function" --> ["do_parse"]
        ["ASYNC_FUNC"] -- "Function" --> ["aio_do_parse"]
        ["MCP_TOOL"] -- "Identifier" --> ["parse_documents"]
    end

    ["Dify_Workflow"] -- "REST_API" --> ["ASYNC_FUNC"]
    ["Coze_Bot"] -- "REST_API" --> ["ASYNC_FUNC"]
    ["RagFlow_Parser"] -- "subprocess" --> ["PARSE_FUNC"]
    ["Cherry_Studio_MCP"] -- "stdio" --> ["MCP_TOOL"]
```
Sources: [projects/README.md:1-6]()

---

# Page: RAG & Plugin Integrations

# RAG & Plugin Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/README.md](projects/README.md)
- [projects/README_zh-CN.md](projects/README_zh-CN.md)

</details>



This page provides integration guides, architecture patterns, and data flow mechanisms for downstream consumers of MinerU output—including Retrieval-Augmented Generation (RAG) frameworks, low-code platforms, AI assistant clients, and enterprise productivity software. It details how external engines interface with MinerU's parsing pipeline, intermediate JSON schemas, and Model Context Protocol (MCP) servers.

---

## 1. Integration Architectures & Data Flow

Downstream systems interface with MinerU through three primary architectural patterns:
1. **Direct API Integration**: Invoking the FastAPI server or internal parsing routines (`do_parse()`, `aio_do_parse()`) to convert documents on-demand.
2. **Model Context Protocol (MCP)**: Exposing document parsing and OCR tools via standard input/output (`stdio`) through `mineru-mcp` for LLM coding assistants and clients.
3. **Native Plugin & Ingestion Engines**: Built-in integrations within platforms such as RagFlow and Dify, where MinerU acts as a selectable document parser.

### Data Flow: From Source to RAG Context

The following diagram bridges natural language system names to internal MinerU code entities (`mineru.parser.MinerUParser` and `mineru.parser.base.ParseResult`).

**Title: MinerU-to-RAG Data Flow Architecture**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PDF["RawPDFDocuments"]
    end

    subgraph "Code_Entity_Space"
        DP["mineru.parser.MinerUParser"]
        Res["mineru.parser.base.ParseResult"]
    end

    subgraph "Downstream_Consumer_Space"
        RF["RagFlowIngestion"]
        DF["DifyWorkflowNode"]
        MCP["mineru-mcpServer"]
    end

    PDF --> DP
    DP --> Res
    Res --> RF
    Res --> DF
    Res --> MCP
```

Sources: [projects/README.md:1-6]()

---

## 2. RAG Framework Integrations

### RagFlow
RagFlow integrates MinerU natively as an advanced PDF parsing engine for enterprise knowledge bases.

*   **Implementation**: RagFlow spawns or communicates with the MinerU executable within its environment container to process documents prior to text chunking and vector embedding.
*   **Configuration**: Users configure environment variables to point to the virtual environment's `mineru` binary or use API bindings.
*   **Workflow**:
    1. Navigate to the Knowledge Base configuration panel.
    2. Locate the **Ingestion Pipeline** settings and find the **PDF Parser** option.
    3. Select **MinerU** from the parser dropdown and save changes.

Sources: [projects/README.md:1-6]()

### Dify
Dify provides an official MinerU plugin via the Dify Marketplace, supporting both official Cloud API and local API deployments.

*   **Tool Nodes**: Provides the `Parse File` tool for incorporation into Dify **Chatflow** or **Workflow** definitions.
*   **Variable Binding**: Maps the MinerU Markdown output (`text`) directly into the LLM context variable.
*   **Advanced Pipeline**: Enables automated batch processing where MinerU output is transformed and stored via downstream connector plugins.

Sources: [projects/README.md:1-6]()

### FastGPT & DataFlow (ADP)
*   **FastGPT**: Integrates MinerU as a system productivity plugin to provide structured document parsing for knowledge base Q&A workflows.
*   **ADP (DataFlow)**: OriginHub's DataFlow platform integrates MinerU within its corpus extraction engine to automate data governance and preparation for model and agent training.

Sources: [projects/README.md:1-6]()

---

## 3. AI Assistant & Plugin Integrations

### Model Context Protocol (MCP)
MinerU exposes an MCP server (`mineru-mcp`) allowing AI clients and coding assistants to execute document parsing natively.

*   **Exposed Tools**:
    *   `parse_documents`: Accepts URLs or local file paths and converts them to structured Markdown.
    *   `get_ocr_languages`: Queries supported OCR language codes.
*   **Client Integration**: Configured in **Cherry Studio**, Cursor, or Claude as a standard input/output (`stdio`) MCP process utilizing `uvx mineru-mcp`.

Sources: [projects/README.md:1-6]()

### Coze, DingTalk, BISHENG, Sider, and ModelWhale
*   **ByteDance Coze**: Available in the Coze Plugin Store, providing `parse_file` tools for zero-code agent workflows.
*   **DingTalk**: Integrates MinerU parsing capabilities into DingTalk Docs and AI Tables via enterprise open platform APIs.
*   **BISHENG**: Utilizes MinerU as an enterprise-grade document extraction plugin.
*   **Sider**: Integrates MinerU within the `Wisebase` browser extension module for personal knowledge management.
*   **ModelWhale**: Leverages MinerU within cloud-based data science environments to accelerate research data extraction.

Sources: [projects/README.md:1-6]()

---

## 4. Ecosystem Summary Table

| Platform | Integration Type | Reference Module | Key Capability |
| :--- | :--- | :--- | :--- |
| **RagFlow** | Native Parser | `projects/README.md` | Deep document understanding for enterprise RAG. |
| **Dify** | Marketplace Plugin | `projects/README.md` | Workflow automation and Chat PDF apps. |
| **Cherry Studio** | MCP Server | `projects/README.md` | Local AI assistant document processing. |
| **FastGPT** | System Plugin | `projects/README.md` | Knowledge base Q&A systems. |
| **Coze** | Plugin Store | `projects/README.md` | Zero-code agent and workflow construction. |
| **DingTalk** | SaaS Integration | `projects/README.md` | Enterprise office document parsing. |
| **BISHENG** | Plugin | `projects/README.md` | Enterprise-grade LLM application platform. |
| **Sider** | Wisebase Module | `projects/README.md` | Browser-based AI knowledge management. |
| **ModelWhale** | Canvas/Notebook | `projects/README.md` | Scientific research data extraction. |
| **DataFlow** | ADP Integration | `projects/README.md` | Automated data governance and preparation. |

Sources: [projects/README.md:1-6]()

---

## 5. Technical Implementation for Developers

When integrating MinerU programmatically into a downstream consumer pipeline, execution flows through core parsing entrypoints that handle backend selection, intermediate JSON compilation, and Markdown rendering.

The following diagram maps natural language invocation steps to the specific backend code entities involved in API and SDK processing.

**Title: Downstream API & Parsing Execution Space**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Files["UserDocumentFiles"]
    end

    subgraph "Code_Entity_Space"
        API["mineru.kit.api_server"]
        Parser["mineru.parser.MinerUParser.parse"]
    end

    subgraph "Downstream_Consumer_Space"
        Client["DownstreamHTTPClient"]
    end

    Files --> Client
    Client --> API
    API --> Parser
```

Sources: [projects/README.md:1-6]()

---

# Page: Agent Skill & FAQ

# Agent Skill & FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [demo/demo.py](demo/demo.py)
- [docs/en/faq/index.md](docs/en/faq/index.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/en/quick_start/extension_modules.md](docs/en/quick_start/extension_modules.md)
- [docs/en/quick_start/index.md](docs/en/quick_start/index.md)
- [docs/en/usage/index.md](docs/en/usage/index.md)
- [docs/zh/faq/index.md](docs/zh/faq/index.md)
- [docs/zh/index.md](docs/zh/index.md)
- [docs/zh/quick_start/extension_modules.md](docs/zh/quick_start/extension_modules.md)
- [docs/zh/quick_start/index.md](docs/zh/quick_start/index.md)
- [docs/zh/usage/index.md](docs/zh/usage/index.md)
- [mkdocs.yml](mkdocs.yml)
- [skills/mineru/SKILL.md](skills/mineru/SKILL.md)

</details>



## Purpose and Scope
This page details the agent integration contract defined in `skills/mineru/SKILL.md`, programmatic Python SDK usage patterns in `demo/demo.py`, structured error codes, and troubleshooting FAQs for MinerU 4.x. It bridges natural language agent interactions with underlying Python modules, CLI entrypoints, and local server subsystems.

Sources: [skills/mineru/SKILL.md:1-136](), [demo/demo.py:1-35]()

## Agent Skill Contract & CLI Protocol (`SKILL.md`)
The agent skill contract ([skills/mineru/SKILL.md]()) defines how LLM agents interact with MinerU as a local document reader. It prescribes specific CLI commands (`mineru parse`, `mineru read`, `mineru search`, `mineru find`), required output formats (`--json`), and persistent navigation locators.

### Locator Syntax
Locators provide stable references for follow-up reads and citations across agent conversational turns:
`doc:{short_id}/tier:{tier}/page:{page_no}/block:{block_no}` [skills/mineru/SKILL.md:27]()

### Core Decision Tree
1. User provides file path and wants content: read plain-text formats directly; otherwise run `mineru parse <file>` [skills/mineru/SKILL.md:72]().
2. User provides a `doc:...` locator: run `mineru read <locator>` [skills/mineru/SKILL.md:73]().
3. User asks to continue from a previous output: follow the `<!-- Next: ... -->` command exactly [skills/mineru/SKILL.md:74]().
4. User asks for a specific page or block after parsing: use `mineru read <locator>`, not a fresh parse [skills/mineru/SKILL.md:75]().
5. User asks to find a document by filename: use `mineru find` [skills/mineru/SKILL.md:76]().
6. User asks to search inside known indexed documents: use `mineru search` [skills/mineru/SKILL.md:77]().
7. User asks for parse/file/doc status: use `mineru show` or `mineru list` [skills/mineru/SKILL.md:78]().
8. User asks to add or refresh a watched folder: use `mineru watch` or `mineru scan` [skills/mineru/SKILL.md:79]().
9. User asks MinerU to forget a file or folder without deleting it: use `mineru forget` [skills/mineru/SKILL.md:80]().
10. User asks to force a reparse: use `mineru parse --force` or `mineru invalidate` [skills/mineru/SKILL.md:81]().
11. User asks for Remote API usage or limits: use `mineru usage --json` [skills/mineru/SKILL.md:82]().

Title: "Agent Command Routing to Code Entities"
```mermaid
graph TD
    AgentNL["AgentNaturalLanguageSpace"] -->|InvokesCLICommand| CLICall["mineru_cli_command"]
    AgentNL -->|CallsPythonSDK| PythonSDK["mineru.parser.parse"]
    
    subgraph CodeEntitySpace
        CLICall -- "e.g., mineru parse" --> MinerU_CLI["mineru.cli"]
        MinerU_CLI --> DoclibApp["mineru.doclib.app.create_app"]
        PythonSDK --> MinerUParser["mineru.parser.MinerUParser"]
        
        DoclibApp --> DatabaseManager["mineru.doclib.core.db.DatabaseManager"]
        DoclibApp --> DoclibServer["mineru.doclib.server.DoclibServer"]
        DoclibServer --> ParseService["mineru.doclib.services.parse_svc.ParseService"]
        
        MinerUParser --> ParseService
    end
```
Sources: [skills/mineru/SKILL.md:1-115](), [demo/demo.py:21-26]()

## Structured Error Codes & Recovery Mechanics
MinerU enforces a structured error model, returning JSON error payloads with specific error codes. Agents must inspect `error.code` rather than string-matching error messages.

### Key Error Codes
| Error Code | Description | Recovery Action |
|---|---|---|
| `quality_tier_unavailable` | Requested quality tier is unsupported or missing runtimes. | Fall back to available tier or install required extras [skills/mineru/SKILL.md:29-30](). |
| `no_engine` | No suitable engine found for the requested operation. | Check `mineru-kit hardware detect` and install necessary dependencies [skills/mineru/SKILL.md:29-30](). |
| `parse_server_unavailable` | The local parse server is not running or unreachable. | Start the `mineru` server or `mineru-kit api-server` [skills/mineru/SKILL.md:29-30](). |
| `remote_not_allowed` | Remote parsing is disabled or not configured. | Enable remote parsing if allowed by user policy [skills/mineru/SKILL.md:29-30](). |

Title: "Structured Error Handling and Validation Architecture"
```mermaid
graph TD
    AgentAction["AgentActionSpace"] -->|TriggersOperation| MinerUOperation["MinerUInternalOperation"]
    MinerUOperation -->|MayRaise| MineruError["mineru.errors.MineruError"]
    
    subgraph CodeEntitySpace
        MineruError -->|GetHttpStatus| HttpStatus["mineru.errors.http_status_for"]
        MineruError -->|GenerateJSONPayload| ErrorResponse["mineru.doclib.types.ErrorResponse"]
        ErrorResponse -->|ReturnedTo| AgentOrUser["AgentOrUser"]
    end

    subgraph ErrorContextAndValidation
        TierCapability["TierCapabilityCheck"] -->|quality_tier_unavailable| MineruError
        EngineAvailability["EngineAvailabilityCheck"] -->|no_engine| MineruError
        ServerReachability["ParseServerReachability"] -->|parse_server_unavailable| MineruError
        RemotePolicy["RemoteParsingPolicy"] -->|remote_not_allowed| MineruError
    end
```
Sources: [skills/mineru/SKILL.md:29-30]()

## Python SDK & Programmatic Demo Integration
Programmatic parsing is supported via the MinerU Python SDK, enabling direct integration into Python applications. The `demo/demo.py` script illustrates basic usage.

```python
# demo/demo.py
from pathlib import Path

from mineru.parser import parse
from mineru.parser.writer import FileBasedDataWriter

def main() -> None:
    demo_dir = Path(__file__).resolve().parent
    pdf_dir = demo_dir / "pdfs"
    pdf_paths = sorted(path for path in pdf_dir.iterdir() if path.is_file() and path.suffix.lower() == ".pdf")
    
    for index, pdf_path in enumerate(pdf_paths, start=1):
        print(f"[{index}/{len(pdf_paths)}] 正在解析：{pdf_path.name}", flush=True)
        result = parse(
            pdf_path,
            tier="standard",
            ocr_mode="auto",
            page_range="all",
        )
        output_dir = demo_dir / "output" / pdf_path.stem
        result.save(FileBasedDataWriter(str(output_dir)))
        print(f"解析完成，共 {len(result.pages)} 页；输出目录：{output_dir}", flush=True)

if __name__ == "__main__":
    main()
```
The `parse` function from `mineru.parser` is the primary entry point for stateless parsing [demo/demo.py:21](). It returns a `ParseResult` object, which can then be saved to various formats using a `DataWriter` [demo/demo.py:30]().

Sources: [demo/demo.py:1-35]()

## Comprehensive Frequently Asked Questions (FAQ)
Common issues and resolutions encountered by users and agents:

### Windows Inference Performance & Engine Installation
- **Symptom:** Windows inference is slow or engine installation fails.
- **Resolution:** The 4.1 base package automatically uses ONNX DirectML or CPU on Windows x64, with `llama.cpp` for the VLM [docs/en/quick_start/index.md:35](). Use `mineru-kit hardware info --json` to inspect the environment. For Torch small models and LMDeploy, install `"mineru[full]>=4.0,<5"` in the virtual environment [docs/en/quick_start/extension_modules.md:9](). Verify Torch CUDA support, GPU drivers, and the Python range of engine wheels. The current version uses `lmdeploy>=0.17.0,<0.19` and Transformers 5 [docs/en/quick_start/extension_modules.md:23]().

Sources: [docs/en/quick_start/extension_modules.md:9](), [docs/en/quick_start/extension_modules.md:23](), [docs/en/quick_start/index.md:35]()

### WSL2 Ubuntu 22.04 `libGL.so.1` Missing Error
- **Symptom:** `ImportError: libGL.so.1: cannot open shared object file: No such file or directory` when running in WSL2 Ubuntu 22.04.
- **Resolution:** Install the missing graphics library via apt:
  ```bash
  sudo apt-get install libgl1-mesa-glx
  ```
  *(Reference: GitHub Issue #388)*

Sources: [skills/mineru/SKILL.md:1-136]()

### 4.x Command, API, and Configuration Changes
- **Symptom:** Old commands, API routes, or configuration keys failing after upgrade.
- **Resolution:** MinerU 4.x introduces significant changes. The WebUI uses `mineru-kit webui` or `mineru-webui` [docs/en/quick_start/index.md:79](). Parsing APIs use `/v1/*` endpoints. Configuration is managed via `config.yaml`. Old `/file_parse`, `/tasks`, and `model.stack` are not directly reusable. Specifically, 4.1 replaces standalone uploads/jobs with a unified `/v1/tasks` API and introduces a separate `file-parse-server` for single-file uploads [docs/en/quick_start/index.md:88]().

Sources: [docs/en/quick_start/index.md:79](), [docs/en/quick_start/index.md:88]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.zcodeignore](.zcodeignore)
- [README.md](README.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/en/quick_start/index.md](docs/en/quick_start/index.md)
- [docs/en/usage/index.md](docs/en/usage/index.md)
- [docs/next/architecture.md](docs/next/architecture.md)
- [docs/next/cli/mineru-kit-parse.md](docs/next/cli/mineru-kit-parse.md)
- [docs/next/cli/mineru-parse.md](docs/next/cli/mineru-parse.md)
- [docs/next/decisions/0016-mineru-kit-parse-command.md](docs/next/decisions/0016-mineru-kit-parse-command.md)
- [docs/next/glossary.md](docs/next/glossary.md)
- [docs/next/middle-json/current-medium.md](docs/next/middle-json/current-medium.md)
- [docs/next/sdk/parser.md](docs/next/sdk/parser.md)
- [docs/next/sdk/tiers-errors.md](docs/next/sdk/tiers-errors.md)
- [docs/next/workflows.md](docs/next/workflows.md)
- [docs/zh/index.md](docs/zh/index.md)
- [docs/zh/quick_start/index.md](docs/zh/quick_start/index.md)
- [docs/zh/usage/index.md](docs/zh/usage/index.md)
- [mineru/types.py](mineru/types.py)
- [mkdocs.yml](mkdocs.yml)
- [skills/mineru/SKILL.md](skills/mineru/SKILL.md)
- [tests/unittest/test_docvortex_import_boundary.py](tests/unittest/test_docvortex_import_boundary.py)
- [tests/unittest/test_pdf_tight_spacing.py](tests/unittest/test_pdf_tight_spacing.py)

</details>



## Purpose and Scope
This section defines MinerU-specific technical terms, data structures, and architectural concepts across the codebase. It bridges natural language descriptions with exact code entities, classes, and file pointers for developers, system integrators, and maintainers.

Sources: [docs/next/glossary.md:1-20]()

---

## Core Product & Architecture Concepts

### Tier
User-visible quality and speed grade for document parsing. Valid values are `"flash"`, `"basic"`, `"standard"`, and `"advanced"`.
*   **Implementation**: Defined in `Tier` [mineru/types.py:87-92]() and validated via `validate_tier()` [mineru/types.py:155-160](). Default selections are managed by tier selection logic [mineru/types.py:169-199]().

### Effort
Internal execution strength derived from the selected `tier` to control model inference budgets and iteration counts.
*   **Implementation**: Encapsulated in runtime option specifications to configure analyzer backends across different document types.

### Doclib
The local document library subsystem responsible for file ingestion, SHA256 deduplication, caching, search indices, and background watch loops.
*   **Implementation**: Coordinated under `mineru/doclib/` services and daemon components [docs/next/architecture.md:21-36](). The main application entry point is `mineru/doclib/app.py`.

### Docvortex
The external shared document schema and type definitions library imported across MinerU for native format parsing and structural representation.
*   **Implementation**: Imported from `docvortex.schema` in `mineru/types.py:6-85](). This includes core schema definitions like `MiddleJson` and `ModelJson`.

### Source Type
Metadata classification indicating the origin, file format, and ingestion channel of a document source.
*   **Implementation**: Handled across upload and ingestion pipelines within doclib and ingestion services [docs/next/architecture.md:32]().

### Owner Scope
The isolation boundary and access control context governing which processes, tokens, or sessions can access specific files, parse results, or asynchronous tasks.
*   **Implementation**: Enforced across API servers, session management, and local daemon state using execution stores and file references [docs/next/architecture.md:46-47]().

### Result Lease
A time-bound claim or reference held by a consumer on a generated parse artifact or temporary download file to prevent premature garbage collection.
*   **Implementation**: Managed via execution stores and reference counters to guarantee artifact persistence during active API requests [docs/next/architecture.md:46-47]().

Sources: [mineru/types.py:6-199](), [docs/next/architecture.md:21-47]()

---

## Data Structures & Representation

### Middle JSON
The standardized intermediate document representation produced by all backends before rendering into Markdown or other output formats (Schema version 2.0).
*   **Implementation**: Represented by `MiddleJson` [mineru/types.py:84]() and stored in the doclib cache [docs/next/architecture.md:39](). Defined strictly by Pydantic v2 models in `docvortex.schema` and re-exported in `mineru/types.py:6-85]().

### ModelJson
The raw or structured output format produced directly by model inference stages prior to middle JSON conversion and clean-up.
*   **Implementation**: Represented by `ModelJson` [mineru/types.py:82]() and defined in `docvortex.schema` [mineru/types.py:6-85](). Used for internal analysis before conversion to `MiddleJson` [docs/next/architecture.md:14]().

### Structured Content
Hierarchical representation of parsed document elements, blocks, and text spans used for advanced navigation, layout fidelity, and content rendering.
*   **Implementation**: Embodied by `Block` and `InlineSpan` types within `docvortex.schema` [mineru/types.py:16-77]().

### Locator
A precise addressing mechanism for locating pages, blocks, or characters within parsed documents (e.g., `doc:{short_id}/tier:{tier}/page:{page_no}/block:{block_no}`).
*   **Implementation**: Used for progressive reading and citation resolution [skills/mineru/SKILL.md:27](). The `ContentReadService` uses locators to retrieve targeted content [docs/next/architecture.md:34]().

### Short ID
A short hash or identifier used to uniquely reference documents and files within the local document library.
*   **Implementation**: Initialized from SHA256 prefixes across doclib services and routing locators [skills/mineru/SKILL.md:27]().

### Envelope
The standardized JSON response structure encapsulating API payloads, metadata, and error codes in compliance with API specifications.
*   **Implementation**: Implemented across REST endpoints to ensure consistent response formatting and status wrapping.

### DataWriter
The internal writer component responsible for serializing parsed pages and sidecar assets into batch storage.
*   **Implementation**: Handled by parse service logic and batch writers within the doclib's execution services [docs/next/architecture.md:33]().

### ParseResult
The standardized container object returned by parsing operations containing rendered outputs, pages, and accessors.
*   **Implementation**: Produced by document analyzer pipelines to encapsulate the parsed document structure and render methods.

Sources: [mineru/types.py:6-85](), [skills/mineru/SKILL.md:27](), [docs/next/architecture.md:14](), [docs/next/architecture.md:33-39]()

---

## Parsing Execution & Backends

### Flash Mode
A fast, CPU-only parsing path used primarily for rapid discovery, previewing, and low-cost indexing without heavy model weights.
*   **Implementation**: Associated with the `"flash"` tier in `mineru/types.py:88` and utilized for native text or non-PDF format extractions [docs/en/quick_start/index.md:46-49]().

### Parse Mode
The operational mode for text extraction and OCR handling during parsing (`"auto"`, `"txt"`, or `"ocr"`).
*   **Implementation**: Passed as parameters like `ocr_mode` to govern whether text layers are read directly or routed through OCR models [docs/en/quick_start/index.md:48-51]().

### Small Backend
The execution engine selection for lightweight local models, choosing between `onnx` and `torch` variants.
*   **Implementation**: Managed via model runtimes supporting ONNX runtimes out of the box with Torch extensions available [docs/en/quick_start/index.md:33]().

### VLM Engine
The inference engine selection for Vision-Language Models, supporting backends such as `vLLM`, `LMDeploy`, `llama.cpp`, and `MLX`.
*   **Implementation**: Configured in model inference runtimes with `llama.cpp` bundled in base installations and high-throughput engines available via extras [docs/en/quick_start/index.md:33-34]().

Sources: [mineru/types.py:88](), [docs/en/quick_start/index.md:33-51]()

---

## Storage, Caching & Library Management

### Parse Batch
Segmented parse result files cached on disk organized by file hash and tier (`parsed/<sha-prefix>/<sha>/<tier>/...`).
*   **Implementation**: Managed by `ParseExecutionService` to save cached artifacts and update local indexes [docs/next/architecture.md:33]().

### Compaction
The background task process that merges overlapping or fragmented parse batches into unified per-page JSON stores.
*   **Implementation**: Background worker process located in doclib to optimize storage efficiency [docs/next/architecture.md:35]().

### Supersession
The cache management process ensuring that newer parse runs or tier updates correctly supersede outdated cache entries without data corruption.
*   **Implementation**: Handled via cache invalidation and queue control services [docs/next/architecture.md:32]().

### FTS
The SQLite-backed full-text search index used to query document content, metadata, and snippets across the library.
*   **Implementation**: Built on top of SQLite database managers to power search and find services [docs/next/architecture.md:44]().

### FileStore / ExecutionStore
The storage managers responsible for persisting uploaded files, temporary assets, and asynchronous job states in API servers.
*   **Implementation**: Core state management components within V1 API servers and task routers [docs/next/architecture.md:19]().

Sources: [docs/next/architecture.md:19](), [docs/next/architecture.md:32-44]()

---

## Services, Client Infrastructure & Integration

### Managed Parse Server
A local parse-server instance whose lifecycle (startup, supervision, and shutdown) is automatically managed by the doclib daemon.
*   **Implementation**: Spun up automatically by WebUI or client interfaces when an external endpoint is not provided [docs/en/quick_start/index.md:76]().

### Endpoint Discovery
The capability of a parse server to publish its supported execution tiers and capabilities dynamically via health endpoints.
*   **Implementation**: Implemented via endpoint configuration files pointing to UDS or TCP loopback sockets [docs/next/architecture.md:25]().

### Artifact Client
A client abstraction responsible for retrieving remote artifacts, model weights, or parsed results from servers.
*   **Implementation**: Utilized in WebUI and SDK client layers, such as `V1ArtifactClient` [docs/next/workflows.md:29]().

Sources: [docs/en/quick_start/index.md:76](), [docs/next/architecture.md:25](), [docs/next/workflows.md:29]()

---

## System to Code Entity Mappings

### Diagram 1: Parsing & Schema Concepts to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_TIER[""Tier""]
        NL_MIDDLE_JSON[""Middle JSON""]
        NL_MODEL_JSON[""ModelJson""]
        NL_PARSER[""ParseResult""]
    end

    subgraph CodeEntitySpace
        CE_TIER["validate_tier() in mineru/types.py:155"]
        CE_MIDDLE_JSON["MiddleJson in mineru/types.py:84"]
        CE_MODEL_JSON["ModelJson in mineru/types.py:82"]
        CE_PARSER["ParseResult in mineru/parser/base.py"]
    end

    NL_TIER --> CE_TIER
    NL_MIDDLE_JSON --> CE_MIDDLE_JSON
    NL_MODEL_JSON --> CE_MODEL_JSON
    NL_PARSER --> CE_PARSER
```
Sources: [mineru/types.py:82-160]()

### Diagram 2: Storage & Services to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NL_COMPACT[""Compaction""]
        NL_FTS[""FTS Index""]
        NL_STORE[""FileStore/ExecutionStore""]
        NL_CLIENT[""Artifact Client""]
    end

    subgraph CodeEntitySpace
        CE_COMPACT["background/compaction.py"]
        CE_FTS["doclib/core/fts.py"]
        CE_STORE["mineru/parser/api_server.py"]
        CE_CLIENT["V1ArtifactClient in workflows"]
    end

    NL_COMPACT --> CE_COMPACT
    NL_FTS --> CE_FTS
    NL_STORE --> CE_STORE
    NL_CLIENT --> CE_CLIENT
```
Sources: [docs/next/architecture.md:19](), [docs/next/architecture.md:35](), [docs/next/architecture.md:44]()