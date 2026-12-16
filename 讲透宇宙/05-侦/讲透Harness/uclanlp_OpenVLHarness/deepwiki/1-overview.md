<!-- source: DeepWiki mcp.deepwiki.com · repo uclanlp/OpenVLHarness · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)
- [assets/teaser-dark.png](assets/teaser-dark.png)
- [assets/teaser.png](assets/teaser.png)
- [docs/runtime.md](docs/runtime.md)
- [evaluation_kit/dataset/README.md](evaluation_kit/dataset/README.md)
- [pyproject.toml](pyproject.toml)

</details>



OpenVLHarness is a training-free harness designed to elevate multimodal large language models (MLLMs) into evidence-based visual reasoners [README.md:9-28](). By integrating native tool-use capabilities, a structured multimodal memory layer, and a Python coding agent, OpenVLHarness enables models to perform complex visual perception, web search, and data computation without requiring any model fine-tuning [README.md:34-40](). Additionally, it includes a robust evaluation kit supporting 22 benchmarks across counting, grounding, multimodal search, general VQA, and spatial understanding [README.md:41-42]().

## System Architecture

The runtime architecture of OpenVLHarness is initialized via `bootstrap.py` (described in `docs/runtime.md`), which resolves agent configurations, instantiates model adapters, and binds capabilities and memory factories [docs/runtime.md:3-6](). 

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      UserQuery["User Visual Question"]
      ModelReasoning["Backbone MLLM Reasoning"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      Bootstrap["bootstrap.py"]
      Agent["MainAgent (openvlharness/agent.py)"]
      Adapter["ModelAdapter (openvlharness/models/)"]
      Caps["Capability Layer (openvlharness/capabilities/)"]
      Mem["MemoryStore (openvlharness/memory.py)"]
    end

    UserQuery --> Bootstrap
    Bootstrap --> Agent
    Bootstrap --> Adapter
    Bootstrap --> Caps
    Bootstrap --> Mem
    Agent --> Adapter
    Agent --> Caps
    Agent --> Mem
    ModelReasoning --> Agent
```
Sources: `docs/runtime.md:3-17`

## Core Capabilities and Evaluation Kit

OpenVLHarness equips MLLMs with nine distinct task-level capabilities—including visual grounding (SAM 3), OCR (PaddleOCR-VL), depth estimation (Depth Anything 3), camera trajectory tracking, zoom-in, text/image search (Serper), webpage visits, and a local Python coding agent [README.md:37-40](). Tool outputs are translated into structured evidence that the backbone model can read and reason over in subsequent turns [README.md:68-70]().

To validate performance, the evaluation kit provides standardized loaders, runners, and judge protocols for 22 primary benchmarks and extended evaluation suites [evaluation_kit/dataset/README.md:9-15]().

Sources: `README.md:37-42`, `evaluation_kit/dataset/README.md:9-15`

---

## Child Pages

For detailed technical documentation, implementation specifics, and operational guides, please refer to the following child pages:

- **1.1 Getting Started & Installation** — Covers environment setup, optional dependency groups (`[qwen]`, `[server]`, `[eval]`), required environment variables, API keys, running the tool router, and execution workflows [README.md:118-133]().
- **1.2 Configuration Files (`configs/`)** — Details agent YAML presets (such as Qwen, GPT-5, GPT-6, and Kimi K3 paper configs), judge parameters in `judge.yaml`, schema validation, and environment variable expansion [README.md:137-146]().
- **1.3 Licensing and Third-Party Components** — Outlines the MIT license terms, the contents of the `LICENSES/` directory, model/benchmark attributions, security policies (`SECURITY.md`), and academic citation metadata [pyproject.toml:11-12](), [THIRD_PARTY_LICENSES.md:1-41](), [CITATION.cff:1-12]().

Sources: `README.md:118-146`, `pyproject.toml:11-12`, `THIRD_PARTY_LICENSES.md:1-41`, `CITATION.cff:1-12`

---

