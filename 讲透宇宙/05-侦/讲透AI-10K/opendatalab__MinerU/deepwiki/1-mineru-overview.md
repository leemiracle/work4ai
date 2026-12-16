<!-- source: DeepWiki mcp.deepwiki.com · repo opendatalab/MinerU · page 1 MinerU Overview · fetched 2026-11-19 -->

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

