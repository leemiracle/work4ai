# Page: Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)
- [examples/local_tools.yaml](examples/local_tools.yaml)
- [pyproject.toml](pyproject.toml)
- [tests/test_examples.py](tests/test_examples.py)

</details>



## Purpose and Scope

This page covers the installation procedures, optional dependency groups, environment variables, API key management, tool router execution, and configuration file structures for **OpenVLHarness**. It provides technical guidance for setting up a development or evaluation environment, initializing the FastAPI tool router, and validating agent setups using provided configuration presets.

Sources: `pyproject.toml`, `examples/local_tools.yaml`, `tests/test_examples.py`

---

## Installation & Optional Dependency Groups

OpenVLHarness is packaged as a standard Python project using `setuptools`. The base installation provisions lightweight dependencies necessary for parsing configurations and handling core utility types. Additional capabilities (such as the FastAPI tool server, Qwen model integrations, testing harness, and evaluation toolkits) are isolated into optional dependency groups defined in `pyproject.toml`.

### Base and Editable Installation

To install OpenVLHarness in editable mode for development, run:

```bash
pip install -e .
```

### Optional Dependency Groups

The package defines several optional dependency groups under `[project.optional-dependencies]` (`[pyproject.toml:36-46]()`):

*   `server`: Installs frameworks required to host the FastAPI tool router and cloud integrations (`fastapi`, `pydantic`, `uvicorn`, `openai`, `boto3`, `matplotlib`).
*   `qwen`: Installs packages needed for native Hugging Face transformer model execution (`transformers`, `jinja2`).
*   `test`: Installs unit testing dependencies (`pytest`, `httpx`).
*   `eval`: Installs heavy evaluation ecosystem packages (`pandas`, `datasets`, `huggingface_hub`, `pycocotools`, `lvis`, `openai`, `tiktoken`, etc.) required to run the 22 benchmarks.

```mermaid
graph TD
    A["User Input"] --> B{"pip install"}
    B -->|"-e ."| C["Core Dependencies: requests, PyYAML, numpy, Pillow, jsonschema"]
    B -->|"[server]"| D["FastAPI, Uvicorn, Pydantic, OpenAI, Boto3"]
    B -->|"[qwen]"| E["Transformers, Jinja2"]
    B -->|"[eval]"| F["Datasets, Pandas, Pycocotools, Hugging Face Hub"]
    B -->|"[test]"| G["Pytest, Httpx"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Dependency resolution and optional group mapping.*

Sources: `pyproject.toml`

---

## Environment Variables and API Keys

OpenVLHarness runtime configurations leverage environment variable interpolation (e.g., `${MODEL_BASE_URL}`, `${MODEL_API_KEY}`, and `${TOOL_SERVER_URL}`) to isolate sensitive credentials and deployment-specific endpoints from configuration files.

### Required and Optional Environment Variables

| Variable Name | Description | Default / Example |
| :--- | :--- | :--- |
| `MODEL_BASE_URL` | Base URL for the OpenAI-compatible model service endpoint | `http://localhost:8000/v1` |
| `MODEL_API_KEY` | API authentication key for the orchestrator or model provider | `sk-...` |
| `TOOL_SERVER_URL` | Base URL pointing to the deployed OpenVLHarness tool router backend | `http://127.0.0.1:8101` |

When evaluating examples or launching programmatic runs via test utilities, these environment variables are injected directly into the runtime environment, as seen in the test suite setup (`[tests/test_examples.py:17-18]()`).

Sources: `examples/local_tools.yaml`, `tests/test_examples.py`

---

## Running the Tool Router

The tool router is exposed as a FastAPI web service, orchestrating capabilities like perception tools, image hosting, and local code execution. 

### Application Factory & Initialization

The FastAPI application instance is created using `create_app` from `openvlharness.services.server` by passing a target YAML configuration path (`[tests/test_examples.py:13]()`). 

```python
from fastapi.testclient import TestClient
from openvlharness.services.server import create_app

# Initialize the server app with an agent configuration path
app = create_app("examples/local_tools.yaml")
```

### Health Check Endpoint

Clients can verify the status of the tool router and the number of active capabilities using the `/health` endpoint (`[tests/test_examples.py:38]()`). A successful response returns:

```json
{"status": "ok", "tools": 2}
```

```mermaid
graph TD
    sub5["Code Entity Space"]
    sub5 --> A["create_app(config_path)"]
    A --> B["openvlharness.services.server"]
    B --> C["FastAPI Instance"]
    C --> D["GET /health"]
    D --> E["Returns Status and Tool Count"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Tool router initialization and health-check data flow.*

Sources: `tests/test_examples.py`

---

## Example Configuration

Configuration files define agent boundaries, maximum iteration loops, memory modules, and available capability toolsets. Below is the example configuration located at `examples/local_tools.yaml` (`[examples/local_tools.yaml:1-40]()`):

```yaml
agent_name: MainAgent
agent_config_version: local_tools_v1
agent:
  model_service: orchestrator
  max_iterations: 15
memory:
  modules: [{name: image}, {name: tool_context}, {name: url}]
  emit_policy: always
capabilities:
  registries: [paper]
  tools:
    zoom:
      backend: zoom_in_image_by_bbox
    coding:
      generator: python_coding_agent
      executor: python_executor_local
services:
  client:
    base_url: ${TOOL_SERVER_URL}
  server:
    host: 127.0.0.1
    port: 8101
    registration: configured_only
  tools:
    zoom_in_image_by_bbox: {}
    python_coding_agent:
      model_service: orchestrator
      context: fresh
    python_executor_local:
      transport: local
      timeout_seconds: 30
  models:
    orchestrator:
      alias: gpt-6-luna
      base: ${MODEL_BASE_URL}
      key: ${MODEL_API_KEY}
      max_tokens: 16000
      reasoning_effort: medium
```

### Configuration Breakdown

*   **`agent`**: Sets the orchestrating model service (`model_service: orchestrator`) and enforcement loops (`max_iterations: 15`).
*   **`memory`**: Declares active memory partitions (`image`, `tool_context`, `url`) with an `always` emission policy.
*   **`capabilities`**: Maps natural language or high-level tools (`zoom`, `coding`) to specific backend executors (`zoom_in_image_by_bbox`, `python_coding_agent`).
*   **`services`**: Configures server binding parameters (`host`, `port`), client base URLs, model endpoints, and timeout thresholds.

Sources: `examples/local_tools.yaml`, `tests/test_examples.py`

---

# Page: Configuration Files (configs/)

# Configuration Files (configs/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/agent/gpt5_paper.yaml](configs/agent/gpt5_paper.yaml)
- [configs/agent/gpt6_astra_paper.yaml](configs/agent/gpt6_astra_paper.yaml)
- [configs/agent/gpt6_luna_paper.yaml](configs/agent/gpt6_luna_paper.yaml)
- [configs/agent/gpt6_sol_paper.yaml](configs/agent/gpt6_sol_paper.yaml)
- [configs/agent/kimi_k3_paper.yaml](configs/agent/kimi_k3_paper.yaml)
- [configs/agent/qwen3_32b_paper.yaml](configs/agent/qwen3_32b_paper.yaml)
- [configs/agent/qwen3_8b_paper.yaml](configs/agent/qwen3_8b_paper.yaml)
- [configs/judge.yaml](configs/judge.yaml)
- [configs/judge_no_judge.yaml](configs/judge_no_judge.yaml)
- [openvlharness/services/tools/grounding_dino/README.md](openvlharness/services/tools/grounding_dino/README.md)
- [openvlharness/services/tools/sam3_segment/README.md](openvlharness/services/tools/sam3_segment/README.md)
- [tests/test_bootstrap.py](tests/test_bootstrap.py)

</details>



## Purpose and Scope

The `configs/` directory contains structured YAML configuration presets used to instantiate the OpenVLHarness agent runtime and evaluation judges. These files define hyperparameter choices, model service endpoints, memory modules, capability registries, and retry policies for reproducing paper experiments across models like GPT-5, GPT-6 (Luna, Sol, Astra), Qwen3-VL (8B, 32B), and Kimi K3. This page details the configuration schema, model-specific presets, judge configurations, and the programmatic validation and environment variable expansion implemented in `openvlharness.bootstrap`.

Sources: `configs/agent/gpt6_luna_paper.yaml:1-91`, `configs/judge.yaml:1-9`, `tests/test_bootstrap.py:1-128`

---

## 1. Agent YAML Presets (`configs/agent/`)

Agent configurations follow a strict versioned schema (`agent_config_version: paper_v1`) defined across various paper presets (`configs/agent/gpt5_paper.yaml`, `configs/agent/gpt6_luna_paper.yaml`, `configs/agent/qwen3_32b_paper.yaml`, `configs/agent/kimi_k3_paper.yaml`, etc.). 

Each configuration document is divided into four main blocks:
- **`agent`**: Defines orchestrator selection, iteration limits (`max_iterations: 15`), context window caps (`max_context_length: 168000`), tool choice strategies (`auto`), and sampling options [configs/agent/gpt6_luna_paper.yaml:4-11]().
- **`memory`**: Specifies memory emission policies (`always`) and active modules such as `image`, `tool_context`, and `url` with specific limits like `webpage_env_update_limit: 20` [configs/agent/gpt6_luna_paper.yaml:12-18]().
- **`capabilities`**: Declares capability registries (`paper`) and maps high-level tools (e.g., `grounding`, `text_search`, `ocr`, `depth`, `camera_pose`, `zoom`, `coding`) to concrete backends [configs/agent/gpt6_luna_paper.yaml:19-41]().
- **`services`**: Configures client timeouts and retry counts (`retry: 8` for orchestrator/router requests, `retry: 2` for auxiliary models), tool server URLs, and model service aliases [configs/agent/gpt6_luna_paper.yaml:42-90]().

### Preset Comparison Matrix

| Preset File | Orchestrator Model Alias | Max Tokens | Reasoning Effort / Temperature | Max Context Length |
| :--- | :--- | :--- | :--- | :--- |
| `configs/agent/gpt5_paper.yaml` | `gpt-5-2025-08-07` | 16,000 | `medium` | 168,000 [configs/agent/gpt5_paper.yaml:7-82]() |
| `configs/agent/gpt6_luna_paper.yaml` | `gpt-6-luna` | 16,000 | `medium` | 168,000 [configs/agent/gpt6_luna_paper.yaml:7-84]() |
| `configs/agent/qwen3_32b_paper.yaml` | `qwen3-vl-32b-instruct` | 12,800 | `temperature: 0.7`, `top_p: 0.8` | 168,000 [configs/agent/qwen3_32b_paper.yaml:7-86]() |
| `configs/agent/kimi_k3_paper.yaml` | `kimi-k3` | 65,536 | `temperature: 0.6`, `top_p: 0.95` | 256,000 [configs/agent/kimi_k3_paper.yaml:10-86]() |

Sources: `configs/agent/gpt5_paper.yaml:1-89`, `configs/agent/gpt6_luna_paper.yaml:1-91`, `configs/agent/qwen3_32b_paper.yaml:1-93`, `configs/agent/kimi_k3_paper.yaml:1-93`

---

## Natural Language Space to Code Entity Space: Agent Resolution

The following diagram bridges natural language concepts from agent configuration files to their corresponding code entities in `openvlharness.bootstrap` and related modules.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent YAML Preset file"]
        B["Orchestrator Service"]
        C["Visual Grounding Capability"]
        D["Python Coding Agent"]
    end

    subgraph "Code Entity Space"
        A -->|"Parsed via"| E["load_agent_config()"]
        E -->|"Instantiates"| F["build_agent()"]
        B -->|"Maps alias to"| G["ModelAdapter"]
        C -->|"Builds via"| H["build_capabilities()"]
        H -->|"Returns"| I["Visual_Grounding_Tool"]
        D -->|"Configures"| J["PythonCodingAgentTool"]
    end
```

Sources: `tests/test_bootstrap.py:13-16`, `tests/test_bootstrap.py:54-84`

---

## 2. Judge Configurations (`configs/judge.yaml`)

Evaluation scoring and answer extraction rely on judge configuration files. 

- **`configs/judge.yaml`**: Standard LLM-backed judge configuration utilizing environment variable expansion for model identifiers and credentials. It specifies retry limits (`retry: 3`) and concurrency (`nproc: 4`) [configs/judge.yaml:1-8]().
- **`configs/judge_no_judge.yaml`**: Direct metrics configuration (`score_mode: constant`) where `model_name` is `null` and concurrency is restricted to single-process execution (`nproc: 1`) [configs/judge_no_judge.yaml:1-5]().

Sources: `configs/judge.yaml:1-9`, `configs/judge_no_judge.yaml:1-6`

---

## 3. Configuration Validation and Environment Variable Expansion

Configurations are processed by `load_agent_config()`, which resolves environment variables matching the `${ENV_VAR}` syntax without mutating the input dictionary [tests/test_bootstrap.py:54-66](). 

### Validation Safeguards
1. **Missing Variables**: If an environment variable referenced in a config file is unset during loading, `load_agent_config()` raises a `ValueError` prior to executing inference or importing backends [tests/test_bootstrap.py:67-72]().
2. **Model Alias Verification**: Unregistered model aliases trigger a validation error directing users to check `model_registry` [tests/test_bootstrap.py:67-77]().
3. **Context Budget Enforcement**: During configuration validation, `max_context_length` must exceed `max_tokens` by at least 512 tokens for the selected orchestrator model. Violations raise a `ValueError` before initializing downstream agent dependencies or loading tokenizers [tests/test_bootstrap.py:86-103]().

Sources: `tests/test_bootstrap.py:54-103`

---

## Natural Language Space to Code Entity Space: Validation Pipeline

This diagram maps configuration validation concepts to validation functions and exception handling routines in the test and bootstrap layer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw YAML Mapping"]
        B["Environment Variables"]
        C["Context Budget Constraints"]
    end

    subgraph "Code Entity Space"
        A -->|"Passed to"| D["load_agent_config()"]
        B -->|"Expanded by regex"| E["os.environ lookup"]
        E -->|"Missing key check"| F["ValueError raised"]
        C -->|"Checked by"| G["test_context_budget_rejected...()"]
        G -->|"Validates against"| H["max_context_length vs max_tokens"]
    end
```

Sources: `tests/test_bootstrap.py:54-103`

---

## Configuration Dataflow and Expansion

```mermaid
graph TD
    subgraph "Configuration Pipeline"
        A["YAML file path or dict"] --> B["load_agent_config()"]
        B --> C["Recursive String Expansion"]
        C --> D["load_agent_config Output dict"]
        D --> E["build_agent()"]
        D --> F["build_capabilities()"]
        E --> G["MainAgent Instance"]
        F --> H["Capability Registry Dict"]
    end
```

Sources: `tests/test_bootstrap.py:13-16`, `tests/test_bootstrap.py:54-84`

---

# Page: Licensing and Third-Party Components

# Licensing and Third-Party Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [LICENSES/HLE-MIT.txt](LICENSES/HLE-MIT.txt)
- [LICENSES/MM-BrowseComp-MIT.txt](LICENSES/MM-BrowseComp-MIT.txt)
- [LICENSES/SAM-LICENSE.txt](LICENSES/SAM-LICENSE.txt)
- [LICENSES/VLMEvalKit-Apache-2.0.txt](LICENSES/VLMEvalKit-Apache-2.0.txt)
- [LICENSES/Vision-DeepResearch-MIT.txt](LICENSES/Vision-DeepResearch-MIT.txt)
- [MANIFEST.in](MANIFEST.in)
- [SECURITY.md](SECURITY.md)
- [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)
- [assets/logo-dark.svg](assets/logo-dark.svg)
- [assets/logo.svg](assets/logo.svg)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page defines the software licensing framework, third-party code attributions, external model and benchmark dependencies, security vulnerability policies, and academic citation metadata for OpenVLHarness. All software licensing structures, compliance files, and security boundary definitions across the repository are documented here.

---

## 1. Core Software License & Packaging

OpenVLHarness is distributed under the MIT License. The primary license text is codified in `LICENSE` and metadata declarations are managed via `pyproject.toml` and `MANIFEST.in`.

```mermaid
graph TD
    A["Release Metadata" / "pyproject.toml"] -->|Declares| B["MIT License" / "project.license"]
    A -->|Includes Files| C["License Repository" / "LICENSE"]
    A -->|Includes Directory| D["Third Party Text" / "LICENSES/*"]
    E["Packaging Manifest" / "MANIFEST.in"] -->|Bundles| C
    E -->|Bundles| D
    E -->|Bundles| F["Citation File" / "CITATION.cff"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

*Diagram 1: Natural Language Space to Code Entity Space mapping for Core Licensing and Packaging structures.*

**Sources:** `pyproject.toml:1-12`, `LICENSE:1-21`, `MANIFEST.in:1-9`

The package definition establishes the project name, version (`0.1.0`), and license fields [pyproject.toml:5-12](). The distribution rules ensure that the root `LICENSE`, `THIRD_PARTY_LICENSES.md`, and all files inside the `LICENSES/` directory are bundled with source distributions [MANIFEST.in:1-2]().

---

## 2. Third-Party Code Adapters and Licenses

The codebase integrates code adapted from several external open-source projects. These components retain their original licenses, which are preserved in the `LICENSES/` directory and tracked in `THIRD_PARTY_LICENSES.md`.

```mermaid
graph TD
    subgraph Natural_Language_Components ["Third-Party Adaptations"]
        NL1["VLMEvalKit Evaluation Kit & Media Helpers"]
        NL2["SAM 3 Visualization Helpers"]
        NL3["MM-BrowseComp Judge Utility"]
        NL4["Vision-DeepResearch Judge Prompts"]
        NL5["Humanity's Last Exam Judge Prompt"]
    end

    subgraph Code_Entity_Space ["Code Implementation Entities"]
        C1["evaluation_kit/ and openvlharness/media.py"]
        C2["openvlharness/services/tools/sam3_segment/viz/"]
        C3["evaluation_kit/dataset/utils/mmbrowsecomp_judge.py"]
        C4["evaluation_kit/dataset/utils/judge_vdr.py"]
        C5["evaluation_kit/dataset/utils/hle_judge.py"]
    end

    subgraph License_Files ["Attribution Artifacts"]
        L1["LICENSES/VLMEvalKit-Apache-2.0.txt"]
        L2["LICENSES/SAM-LICENSE.txt"]
        L3["LICENSES/MM-BrowseComp-MIT.txt"]
        L4["LICENSES/Vision-DeepResearch-MIT.txt"]
        L5["LICENSES/HLE-MIT.txt"]
    end

    NL1 --> C1 & L1
    NL2 --> C2 & L2
    NL3 --> C3 & L3
    NL4 --> C4 & L4
    NL5 --> C5 & L5

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

*Diagram 2: Mapping of external algorithmic contributions to internal source paths and license text files.*

**Sources:** `THIRD_PARTY_LICENSES.md:1-41`, `LICENSES/VLMEvalKit-Apache-2.0.txt:1-126`, `LICENSES/SAM-LICENSE.txt:1-62`, `LICENSES/MM-BrowseComp-MIT.txt:1-22`, `LICENSES/Vision-DeepResearch-MIT.txt:1-22`, `LICENSES/HLE-MIT.txt:1-22`

The third-party code integrations break down into distinct modules:
- **VLMEvalKit**: Evaluation runner framework components under `evaluation_kit/` and image helper utilities in `openvlharness/media.py` are adapted under the Apache License 2.0 [THIRD_PARTY_LICENSES.md:8-14] [LICENSES/VLMEvalKit-Apache-2.0.txt:1-3].
- **SAM 3**: Visualization routines located at `openvlharness/services/tools/sam3_segment/viz/` are derived from Meta Platforms' SAM 3 codebase and are governed by the SAM License [THIRD_PARTY_LICENSES.md:15-20] [LICENSES/SAM-LICENSE.txt:1-4].
- **MM-BrowseComp**: Judge prompt logic, retry protocols, and response parsers in `evaluation_kit/dataset/utils/mmbrowsecomp_judge.py` are licensed under the MIT License [THIRD_PARTY_LICENSES.md:21-27] [LICENSES/MM-BrowseComp-MIT.txt:1-3].
- **Vision-DeepResearch**: Judge prompts in `evaluation_kit/dataset/utils/judge_vdr.py` and auxiliary search prompts are licensed under the MIT License [THIRD_PARTY_LICENSES.md:28-35] [LICENSES/Vision-DeepResearch-MIT.txt:1-3].
- **Humanity's Last Exam (HLE)**: Judge implementations in `evaluation_kit/dataset/utils/hle_judge.py` are licensed under the MIT License [THIRD_PARTY_LICENSES.md:36-40] [LICENSES/HLE-MIT.txt:1-3].

**Sources:** `THIRD_PARTY_LICENSES.md:1-41`

---

## 3. External Models, Services, and Datasets

OpenVLHarness relies on external models, weights, hosted APIs, and evaluation datasets downloaded at runtime. These components are not bundled in the repository and are governed by their respective upstream terms:

| Component / Model Name | Upstream Identifier | Governing License / Terms |
| :--- | :--- | :--- |
| **SAM 3** | `facebook/sam3` (Meta) [THIRD_PARTY_LICENSES.md:48-49]() | SAM License (gated access) [THIRD_PARTY_LICENSES.md:48-49]() |
| **Depth Anything 3** | `depth-anything/DA3NESTED-GIANT-LARGE` [THIRD_PARTY_LICENSES.md:50-52]() | CC BY-NC 4.0 (Non-commercial) [THIRD_PARTY_LICENSES.md:50-52]() |
| **PaddleOCR-VL** | `PaddlePaddle/PaddleOCR-VL-1.5` [THIRD_PARTY_LICENSES.md:53-54]() | Apache License 2.0 [THIRD_PARTY_LICENSES.md:53-54]() |
| **Qwen3-VL** | `Qwen/Qwen3-VL-8B-Instruct` (Alibaba) [THIRD_PARTY_LICENSES.md:55-56]() | Apache License 2.0 [THIRD_PARTY_LICENSES.md:55-56]() |
| **GroundingDINO** | `IDEA-Research/grounding-dino-base` [THIRD_PARTY_LICENSES.md:57-58]() | Apache License 2.0 [THIRD_PARTY_LICENSES.md:57-58]() |
| **Serper API** | Web/Lens/Scrape services [THIRD_PARTY_LICENSES.md:61-62]() | Serper Terms of Service [THIRD_PARTY_LICENSES.md:61-62]() |
| **Evaluation Datasets** | Hugging Face Dataset repository [THIRD_PARTY_LICENSES.md:66-69]() | Original author licenses per dataset split [THIRD_PARTY_LICENSES.md:68-69]() |

**Sources:** `THIRD_PARTY_LICENSES.md:42-70`

---

## 4. Security Policy and Trust Boundaries

The security implications of running agentic tool loops, executing model-generated code, and handling remote endpoints are outlined in `SECURITY.md`.

### Vulnerability Reporting
Security vulnerabilities must be reported privately through GitHub's private vulnerability reporting feature (via the repository's **Security** tab) rather than through public issues [SECURITY.md:3-7]().

### Execution Trust Boundaries
- **Generated Python Execution:** The coding agent executes model-generated Python code directly inside a subprocess on the host system under the executing user's credentials [SECURITY.md:11-14](). Execution deadlines do not isolate the environment, and detached child processes can outlive the parent worker [SECURITY.md:11-14]().
- **Tool Router and GPU Services:** Microservice workers (such as SAM 3, OCR, and Depth Anything 3) bind to `127.0.0.1` by default (`services.server.host`) and are unauthenticated [SECURITY.md:15-20](). Exposing these services beyond loopback or a trusted private network permits unauthorized resource usage [SECURITY.md:15-20]().
- **Environment & Pickle Ingestion:** Evaluation loaders read local pickle caches and `./.env` configuration variables from the working directory, requiring execution exclusively within trusted directories [SECURITY.md:21-24]().

### Data Exfiltration and External API Calls
- **Model Endpoints:** Question text, images, and tool evidence are transmitted to primary and auxiliary model endpoints [SECURITY.md:28-29]().
- **Search Services:** Search queries and target webpage URLs are processed by Serper [SECURITY.md:30]().
- **Cloud Storage:** Reverse image search uploads query objects to configured S3 or GCS buckets under `tool-uploads/<sha256>.<ext>`, providing a signed URL valid for one hour [SECURITY.md:31-33](). Lifecycle policies must be managed independently to prune stored objects [SECURITY.md:33]().

**Sources:** `SECURITY.md:1-39`

---

## 5. Citation Metadata

Research using OpenVLHarness should cite the software package and accompanying paper using the metadata provided in `CITATION.cff`.

```yaml
cff-version: 1.2.0
message: "If you use OpenVLHarness in your research, please cite the paper below."
title: "OpenVLHarness"
type: software
version: "0.1.0"
license: MIT
url: "https://openvlharness.github.io/"
repository-code: "https://github.com/uclanlp/OpenVLHarness"
preferred-citation:
  type: article
  title: "OpenVLHarness: Real World Visual Agentic Tool-Use with Multimodal Memory"
  journal: "arXiv preprint arXiv:2610.26860"
  year: 2026
  month: 10
  doi: "10.48550/arXiv.2610.26860"
  url: "https://arxiv.org/abs/2610.26860"
```

**Sources:** `CITATION.cff:1-94`

---

# Page: Agent Runtime Architecture

# Agent Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/runtime.md](docs/runtime.md)
- [evaluation_kit/dataset/README.md](evaluation_kit/dataset/README.md)
- [openvlharness/agent/agent.py](openvlharness/agent/agent.py)
- [openvlharness/bootstrap.py](openvlharness/bootstrap.py)
- [openvlharness/services/degradation.py](openvlharness/services/degradation.py)
- [openvlharness/services/server.py](openvlharness/services/server.py)
- [openvlharness/services/tools/python_coding_agent/tool.py](openvlharness/services/tools/python_coding_agent/tool.py)
- [tests/test_agent.py](tests/test_agent.py)
- [tests/test_capabilities.py](tests/test_capabilities.py)
- [tests/test_security_boundaries.py](tests/test_security_boundaries.py)

</details>



## Purpose and Scope

OpenVLHarness provides a training-free, evidence-based agent runtime that equips Multimodal Large Language Models (MLLMs) with visual tool-use and persistent multimodal memory [README.md:34-40](). For each evaluation question, the runtime orchestrates interaction between the core reasoning engine (`MainAgent`), persistent per-question memory (`MemoryStore`), a set of task-level capabilities, and backend services via a tool router [docs/runtime.md:1-24](). 

This page provides a high-level parent overview of the agent runtime architecture. Detailed technical mechanics for each subsystem are documented in their respective child pages:
- [Bootstrap and Agent Loop](#2.1)
- [Multimodal Memory](#2.2)
- [Capability Layer](#2.3)
- [Model Services and Adapters](#2.4)

Title: "Agent Runtime Entity Mapping"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Agent Configuration YAML"]
        B["Main Agent Loop"]
        C["Multimodal Memory Store"]
        D["Capability Abstractions"]
        E["Tool Router & Services"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        F["openvlharness/bootstrap.py:load_agent_config"]
        G["openvlharness/agent/agent.py:MainAgent"]
        H["openvlharness/memory/store.py:MemoryStore"]
        I["openvlharness/capabilities/"]
        J["openvlharness/services/server.py:create_app"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
Sources: `openvlharness/bootstrap.py:63-81]`, `openvlharness/agent/agent.py:24-30]`, `docs/runtime.md:1-17]`, `openvlharness/services/server.py:76-94]`

---

## 2.1. Bootstrap and Agent Loop

The bootstrap subsystem resolves system configuration files, validates schemas, and instantiates runtime dependencies without dynamic backend discovery during inference [docs/runtime.md:3-5](). The `MainAgent` class coordinates the iteration loop, turn ordering, tool selection, and stopping conditions [docs/runtime.md:19](). 

For full technical details on YAML resolution, the `MainAgent` iteration loop, turn ordering rules, stopping conditions, and `VirtualCall` records, see [Bootstrap and Agent Loop](#2.1).

Sources: `openvlharness/bootstrap.py:63-81]`, `openvlharness/agent/agent.py:24-117]`, `docs/runtime.md:1-19]`

---

## 2.2. Multimodal Memory

The multimodal memory subsystem isolates state per question, ensuring each query begins with a fresh memory context [README.md:71](). `MemoryStore` manages image registries, data binding descriptors, URL references, and Environment Update blocks that append observations back into the conversation context [docs/runtime.md:22-23]().

For deep technical coverage on handle naming rules (`input_image_N`, `tool_generated_image_N`), run states, image/url/binding registries, and Environment Update insertion policies, see [Multimodal Memory](#2.2).

Sources: `openvlharness/memory/store.py]`, `docs/runtime.md:32-69]`, `tests/test_capabilities.py:105-115]`

---

## 2.3. Capability Layer

The capability layer bridges raw backend tool outputs and model-facing evidence. Nine distinct task-level interfaces handle argument translation, artifact registration, and response rendering [README.md:68-70](). Capabilities ensure that backend-specific structures (such as bounding boxes, RLE masks, depth float arrays, and OCR text) are converted into standardized, typed canonical outputs.

For detailed specifications on the nine capabilities, rendering logic, public schemas, and schema stability fixtures, see [Capability Layer](#2.3).

Sources: `README.md:79-90]`, `docs/runtime.md:20-31]`, `tests/test_capabilities.py:30-36]`

---

## 2.4. Model Services and Adapters

Model integration relies on `ModelAdapter` and `AuxiliaryModel` classes defined in the services layer [openvlharness/services/models.py](). These adapters abstract provider-specific payload formatting (such as OpenAI Chat Completions vs. Responses API), handle context compaction, normalize tool calls, and manage raw trace exports [docs/runtime.md:70-78]().

For detailed coverage on model protocols, `model_registry.yaml`, request retries, context policies, and raw trace capture, see [Model Services and Adapters](#2.4).

Sources: `openvlharness/services/models.py]`, `docs/runtime.md:70-100]`, `openvlharness/bootstrap.py:13-14]`

---

## Subsystem Interaction Flow

Title: "Per-Question Execution Flow"
```mermaid
sequenceDiagram
    participant User as "User Query"
    participant Boot as "bootstrap.py:load_agent_config"
    participant Agent as "agent.py:MainAgent"
    participant Mem as "MemoryStore"
    participant Adapter as "ModelAdapter"
    participant Client as "ToolClient"

    User->>Boot: "Load Agent YAML"
    Boot->>Agent: "Build MainAgent & Capabilities"
    Agent->>Mem: "MemoryStore()"
    Agent->>Mem: "memory.start(question)"
    loop Max Iterations
        Agent->>Adapter: "generate_text / chat completion"
        Adapter-->>Agent: "Tool Call / Final Answer"
        alt Tool Execution
            Agent->>Client: "client.execute(tool_name, args)"
            Client-->>Agent: "CapabilityResult & Evidence"
            Agent->>Mem: "Register images & bindings"
            Mem-->>Agent: "Environment Update block"
        end
    end
    Agent-->>User: "Prediction & Trajectory"
```
Sources: `openvlharness/bootstrap.py:63-96]`, `openvlharness/agent/agent.py:62-117]`, `openvlharness/memory/store.py]`, `openvlharness/services/client.py]`

---

# Page: Bootstrap and Agent Loop

# Bootstrap and Agent Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/runtime.md](docs/runtime.md)
- [evaluation_kit/dataset/README.md](evaluation_kit/dataset/README.md)
- [openvlharness/agent/agent.py](openvlharness/agent/agent.py)
- [openvlharness/bootstrap.py](openvlharness/bootstrap.py)
- [openvlharness/services/degradation.py](openvlharness/services/degradation.py)
- [openvlharness/services/server.py](openvlharness/services/server.py)
- [openvlharness/services/tools/python_coding_agent/tool.py](openvlharness/services/tools/python_coding_agent/tool.py)
- [tests/test_agent.py](tests/test_agent.py)
- [tests/test_bootstrap.py](tests/test_bootstrap.py)
- [tests/test_capabilities.py](tests/test_capabilities.py)
- [tests/test_security_boundaries.py](tests/test_security_boundaries.py)

</details>



The bootstrap phase and agent loop constitute the core orchestration engine of OpenVLHarness. They bridge the gap between static user configuration files and dynamic, multi-turn multimodal agent execution. The bootstrap subsystem loads agent-system YAML configurations, resolves environment variables, validates runtime bounds, and constructs the primary `MainAgent` instance alongside its model adapter and tool capabilities. The agent loop coordinates question-level memory initialization, turn ordering, single-call enforcement, tool execution via `VirtualCall` records, and terminal stopping conditions.

---

## Configuration Loading and YAML Resolution

The bootstrap process begins with `load_agent_config` in `[openvlharness/bootstrap.py:63-136]()`, which accepts either a Python mapping or a path to a YAML agent preset. Configuration files undergo environment variable substitution via `expand_environment` [openvlharness/bootstrap.py:48-60](), scanning for `${VAR}` patterns [openvlharness/bootstrap.py:35-44]() and raising a `ValueError` if required variables are unset [openvlharness/bootstrap.py:53-60]().

The configuration schema enforces strict structural boundaries:
- `agent_name` must be explicitly set to `"MainAgent"` [openvlharness/bootstrap.py:88-89]().
- Top-level sections are restricted to `agent_name`, `agent_config_version`, `agent`, `memory`, `capabilities`, and `services` [openvlharness/bootstrap.py:90-92]().
- Model adapters and client connections are validated during configuration loading without triggering network inference or lazy backend imports [openvlharness/bootstrap.py:79-80]().

```mermaid
flowchart TD
    ConfigInput["Config Input (YAML/Dict)"] --> LoadConfig["load_agent_config(config)"]
    LoadConfig --> ExpandEnv["expand_environment()"]
    ExpandEnv --> ValidateStructure["Validate Sections & Keys"]
    ValidateStructure --> CheckMemory["memory_factory()"]
    CheckMemory --> ValidateServices["Validate Client/Server/Models"]
    ValidateServices --> ValidConfig["Validated Config Mapping"]

    sub-source [openvlharness/bootstrap.py:63-136]
```
Sources: `[openvlharness/bootstrap.py:63-136]()`

---

## Agent Initialization and Capabilities Wiring

Once configuration validation succeeds, `build_agent` or `build_capabilities` instantiates the runtime entities. OpenVLHarness relies on a static allowlist of nine paper capabilities (`PAPER_CAPABILITIES`) mapped to their respective backends (`PAPER_BACKENDS`) [openvlharness/bootstrap.py:16-21](). 

The `MainAgent` class is initialized in `[openvlharness/agent/agent.py:36-61]()` with:
- A `model_adapter` configured for the orchestrator model profile [openvlharness/agent/agent.py:50]().
- A capability mapping (`capabilities`) associating public tool names to their execution handlers [openvlharness/agent/agent.py:51]().
- A `memory_factory` zero-argument callable responsible for instantiating fresh question-level `MemoryStore` objects [openvlharness/agent/agent.py:52]().
- System prompts, user prefixes, iteration caps (`max_iterations`), and tool selection parameters [openvlharness/agent/agent.py:53-57]().

```mermaid
flowchart LR
    Config["Validated Config"] --> BuildAgent["build_agent()"]
    BuildAgent --> BuildCaps["build_capabilities()"]
    BuildCaps --> MapCaps["Map Capabilities to Tools"]
    BuildAgent --> InitAdapter["ModelAdapter(model_service)"]
    BuildAgent --> InitAgent["MainAgent(...)"]
    InitAdapter --> InitAgent
    MapCaps --> InitAgent

    sub-source [openvlharness/bootstrap.py:1-136], [openvlharness/agent/agent.py:36-61]
```
Sources: `[openvlharness/bootstrap.py:1-136]`, `[openvlharness/agent/agent.py:36-61]()`

---

## MainAgent Iteration Loop and Turn Ordering

When an evaluation task or user query arrives, `MainAgent.generate()` initiates a fresh execution context `[openvlharness/agent/agent.py:62-117]()`. It normalizes the input, initializes a fresh `MemoryStore` via `self.memory_factory()`, and encodes initial system and user messages into chat history `[openvlharness/agent/agent.py:84-90]()`.

The core iterative logic resides in `_run()` `[openvlharness/agent/agent.py:118-139]()`, which loops up to `max_iterations` (defaulting to 15 in paper presets) `[docs/runtime.md:70]`:
1. **Turn Budget & Nudges**: On the final available iteration, an automated user nudge is injected: `"Please provide your best final answer now if enough information is available."` `[openvlharness/agent/agent.py:136-139]()`.
2. **Model Request**: The model adapter generates a response given the current message history and public JSON tool schemas (`self.json_schema`) `[openvlharness/agent/agent.py:59-60]()`.
3. **Turn Ordering & Enforcement**: Tool calls are parsed from the model response. If a turn requests more than one simultaneous tool call, execution of all requested tools is suppressed, returning an error prompting the model for strict single-call-per-turn execution `[docs/runtime.md:84-85]()`.

```mermaid
flowchart TD
    Start["MainAgent.generate()"] --> Normalize["normalize_input()"]
    Normalize --> NewMem["memory_factory()"]
    NewMem --> EncodeHist["Encode Initial History"]
    EncodeHist --> IterLoop["_run() Iteration Loop"]
    IterLoop --> CheckLimit{{"Iteration < max_iterations?"}}
    CheckLimit -- Yes --> ModelReq["ModelAdapter.generate()"]
    ModelReq --> ParseCalls{{"Tool Calls Present?"}}
    ParseCalls -- Yes --> ValidateSingleCall{{"Single Tool Call?"}}
    ValidateSingleCall -- No --> RejectMulti["Reject: One Call Per Turn"]
    ValidateSingleCall -- Yes --> ExecTool["Execute VirtualCall"]
    ParseCalls -- No --> ExtractAnswer["Extract Final Answer"]
    CheckLimit -- No --> LimitMsg["Return limit_msg"]

    sub-source [openvlharness/agent/agent.py:62-139], [docs/runtime.md:70-85]
```
Sources: `[openvlharness/agent/agent.py:62-139]`, `[docs/runtime.md:70-85]()`

---

## Stopping Conditions and Final Answer Extraction

The agent loop terminates under three distinct conditions:
1. **Natural Completion**: The model produces a text response without invoking any tools, containing the final answer (often enclosed in `<answer>` tags depending on the model profile) `[docs/runtime.md:72-78]()`.
2. **Iteration Exhaustion**: When `max_iterations` is reached without a concluding final answer, the loop exits with `limit_msg` (`"Error: Reached the iteration limit without a final answer."`), which avoids numerical prefix contamination in metric evaluations `[openvlharness/agent/agent.py:34]`, `[docs/runtime.md:70]`.
3. **Runtime Faults**: Unhandled inference exceptions or system crashes catch into `Trajectory.error`, preserving partial execution histories, tool detections, and raw trace data if enabled `[openvlharness/agent/agent.py:95-116]()`.

Sources: `[openvlharness/agent/agent.py:31-116]`, `[docs/runtime.md:70-78]()`

---

## VirtualCall Records and Capability Execution

Each tool invocation is encapsulated as a `VirtualCall` object carrying a native call ID, target tool name, and validated arguments `[docs/runtime.md:25-30]()`. 

When a tool executes:
- The corresponding capability parses arguments and invokes the underlying backend service or code executor.
- A `CapabilityResult` is produced, containing success status, canonical data structures, model-facing evidence blocks, and artifact references `[docs/runtime.md:25-26]()`.
- Private trace fields preserve concrete backend payloads, raw envelopes, and grounding sidecars, while canonical fields expose standardized outputs (where `null` indicates unavailability and empty lists indicate evaluated empty collections) `[docs/runtime.md:27-29]()`.
- Successfully executed calls register resulting image handles, typed data bindings, and webpage references into the `MemoryStore` before appending structured Environment Update summaries to the conversation history `[docs/runtime.md:38-48]()`.

```mermaid
flowchart TD
    VirtualCallRecord["VirtualCall(call_id, name, args)"] --> CapabilityInvoke["Capability.invoke()"]
    CapabilityInvoke --> ClientExec["ToolClient.execute()"]
    ClientExec --> BackendProcess["Backend Service Execution"]
    BackendProcess --> CapabilityResult["CapabilityResult(ok, data, evidence, artifacts)"]
    CapabilityResult --> MemoryReg["MemoryStore.register(...)"]
    MemoryReg --> EnvUpdate["Environment Update Rendered"]
    EnvUpdate --> HistoryAppend["Append Tool Response & Update to History"]

    sub-source [docs/runtime.md:25-51], [tests/test_capabilities.py:86-88]
```
Sources: `[docs/runtime.md:25-51]`, `[tests/test_capabilities.py:86-88]()`

---

# Page: Multimodal Memory

# Multimodal Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/runtime.md](docs/runtime.md)
- [evaluation_kit/dataset/README.md](evaluation_kit/dataset/README.md)
- [openvlharness/media.py](openvlharness/media.py)
- [openvlharness/memory/images.py](openvlharness/memory/images.py)
- [openvlharness/memory/urls.py](openvlharness/memory/urls.py)
- [openvlharness/services/tools/base.py](openvlharness/services/tools/base.py)
- [tests/fixtures/memory_old_release.json](tests/fixtures/memory_old_release.json)
- [tests/test_memory.py](tests/test_memory.py)

</details>



## Purpose and Scope
This page details the implementation of the `OpenVLHarness` Multimodal Memory system, located in the `openvlharness/memory/` package. The memory subsystem maintains addressable references to user-provided images, tool-generated images, web pages, and typed numerical bindings (such as depth arrays and segmentation masks) throughout the lifetime of a single question session. Each evaluation question initializes with a pristine, isolated memory store [README.md:39-40](), [docs/runtime.md:22-23]().

Sources: [README.md:39-40](), [docs/runtime.md:22-23]()

---

## 1. MemoryStore and State Lifecycle
The central orchestrator for memory persistence is `MemoryStore`, which encapsulates separate state structures for images (`ImagesState`), webpages (`UrlsState`), and typed data bindings (`BindingsState`). 

When a new question begins, `MemoryStore.start()` clears prior state structures, resets increment counters, and ingests user-supplied input files into the image registry [tests/test_memory.py:76-98](). Thread safety is guaranteed per question scope, allowing parallel worker pools to execute distinct question contexts without collision [tests/test_memory.py:102-118]().

```mermaid
flowchart TD
    sub5["NaturalLanguageSpace: QuestionInitialization"]
    sub6["CodeEntitySpace: MemoryStoreLifecycle"]
    sub5 --> sub6
    Start["NewQuestionEvent"] -->|Calls| MS[MemoryStore]
    MS -->|Resets| IRS["ImagesState()"]
    MS -->|Resets| URS["UrlsState()"]
    MS -->|Resets| BRS["BindingsState()"]
    IRS -->|Allocates| InitImg["input_image_N"]
```
Sources: [docs/runtime.md:22-23](), [tests/test_memory.py:76-118]()

---

## 2. Image Registry and Handle Naming
Images are registered under strict handle naming conventions. Initial inputs supplied by the benchmark loader or user are labeled sequentially as `input_image_1`, `input_image_2`, etc. Images produced by tools (such as crop or zoom operations) receive `tool_generated_image_N` identifiers, allocated via incrementing counters [docs/runtime.md:38-39](), [openvlharness/memory/images.py:35-38]().

### Handle Resolution Mechanics
- **Data URL Deduplication:** Identical base64 data URLs do not duplicate pixel payloads; instead, they resolve to the existing reference ID while registering additional aliases [openvlharness/memory/images.py:41-76]().
- **Alias Resolution:** Aliases (e.g., `image_1`, custom names) are normalized case-insensitively via `_normalize_image_alias()` [openvlharness/memory/images.py:14-19]().
- **Lazy Remote URLs:** Remote HTTP(S) image URLs encountered in text are registered via `register_image_url_lazy()`, deferring actual network fetching until the first explicit resolution request [openvlharness/memory/images.py:99-117]().

```mermaid
flowchart TD
    sub1["NaturalLanguageSpace: ImageReferenceResolution"]
    sub2["CodeEntitySpace: ImageRegistryFunctions"]
    sub1 --> sub2
    RawInput["RemoteOrLocalImage"] -->|ProcessedBy| RouterFn["register_image_url_lazy"]
    RouterFn -->|Checks| DictLookup["ImagesState.url_to_ref"]
    DictLookup -->|Miss| GenID["next_tool_generated_image_ref_id"]
    GenID -->|Stores| Reg["ImagesState.registry"]
```
Sources: [docs/runtime.md:38-42](), [openvlharness/memory/images.py:14-152]()

---

## 3. URL Registry and Webpage References
Webpage references discovered during text search or webpage visits are managed separately from visual image handles. 

### Webpage Tracking and Rewriting
- **Identifier Assignment:** Webpage URLs are stripped of trailing punctuation and assigned sequential handles of the form `webpage_url_N` via `register_webpage_url()` [openvlharness/urls.py:51-89]().
- **Text Rewriting:** `rewrite_search_result_text()` scans search evidence strings for raw HTTP(S) URLs, substituting them with bracketed memory handles (`[webpage_url_N]` or `[tool_generated_image_N]`) depending on whether the link suffix matches known image extensions or explicit markers [openvlharness/memory/urls.py:92-154]().

| Registry Type | Handle Pattern | Producing Tool / Source | Storage Map |
| --- | --- | --- | --- |
| User Image | `input_image_N` | User input / Dataset | `ImagesState.registry` |
| Tool Image | `tool_generated_image_N` | `Zoom_In_Tool`, `Perception` | `ImagesState.registry` |
| Webpage URL | `webpage_url_N` | `Text_Search_Tool`, `Webpage_Visit` | `UrlsState.webpage_registry` |

Sources: [openvlharness/memory/urls.py:51-154]()

---

## 4. Typed Data Bindings and Coding Agent View
Beyond images and web links, the memory store handles structured numerical artifacts like depth estimation arrays (stored as `float32` numpy tensors) and SAM3 segmentation RLE masks [docs/runtime.md:52-54](), [tests/test_memory.py:52-57]().

### Validation Constraints
- Depth arrays undergo strict validation verifying base64 decodability, positive dimensions matching `[height, width]` orientation, exact byte counts for `float32`, and finiteness checks before committing bindings to memory [docs/runtime.md:59-63]().
- The local Python coding agent receives direct copies of these structured arrays via data catalog bindings, enabling programmatic computation over visual tool outputs [docs/runtime.md:52-55]().

Sources: [docs/runtime.md:52-63](), [tests/test_memory.py:52-57]()

---

## 5. Environment Update Blocks
At the conclusion of each turn, the harness injects an Environment Update block into the model's context to inform it of newly registered memory contents.

### Emission Policies
- **Inventory Order:** Environment Updates enumerate images, data bindings, and webpages in that specific sequence following a static preamble [docs/runtime.md:64]().
- **Emission Control:** 
  - The `always` policy appends the complete inventory after every turn.
  - The `on_change` policy suppresses emissions unless image sources, webpage counts, or binding counts have been modified [docs/runtime.md:65-68]().
- **URL Eviction Limits:** The active URL listing retains the latest 20 entries, preserving historical references without unbounded context growth [docs/runtime.md:68]().

Sources: [docs/runtime.md:64-68]()

---

# Page: Capability Layer

# Capability Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openvlharness/capabilities/_images.py](openvlharness/capabilities/_images.py)
- [openvlharness/capabilities/camera_pose.py](openvlharness/capabilities/camera_pose.py)
- [openvlharness/capabilities/coding.py](openvlharness/capabilities/coding.py)
- [openvlharness/capabilities/depth.py](openvlharness/capabilities/depth.py)
- [openvlharness/capabilities/grounding.py](openvlharness/capabilities/grounding.py)
- [openvlharness/capabilities/image_search.py](openvlharness/capabilities/image_search.py)
- [openvlharness/capabilities/ocr.py](openvlharness/capabilities/ocr.py)
- [openvlharness/capabilities/text_search.py](openvlharness/capabilities/text_search.py)
- [openvlharness/capabilities/web_visit.py](openvlharness/capabilities/web_visit.py)
- [openvlharness/capabilities/zoom.py](openvlharness/capabilities/zoom.py)
- [tests/fixtures/capabilities/public_schemas.json](tests/fixtures/capabilities/public_schemas.json)

</details>



## Purpose and Scope

The Capability Layer is the architectural boundary in OpenVLHarness that bridges model-facing tool declarations with backend execution infrastructure. It defines the nine core model-facing capabilities available to Multimodal Large Language Models (MLLMs), handles the translation and validation of tool arguments (including runtime image references like `input_image_N` and `tool_generated_image_N`), normalizes heterogeneous backend results into structured public schemas, and orchestrates how raw tool outputs are rendered into multimodal evidence messages (`user_message`) for subsequent model turns.

Sources: `openvlharness/capabilities/_images.py:1-4`, `openvlharness/capabilities/grounding.py:1-5`, `openvlharness/capabilities/coding.py:1-6`

---

## The Nine Model-Facing Capabilities

OpenVLHarness implements nine specialized capabilities that expose perception, search, spatial reasoning, and coding utilities to the agent. Each capability inherits from `BaseCapability` and declares a public function-calling schema, a mapping of backend identifiers, and custom output processing logic.

| Capability Name | Code Module | Primary Backend | Core Responsibility |
| :--- | :--- | :--- | :--- |
| `Visual_Grounding_Tool` | `openvlharness/capabilities/grounding.py` | `visual_grounding` | Detects and segments objects matching a text query, returning 0–1000 normalized bboxes and annotated images. |
| `OCR_Tool` | `openvlharness/capabilities/ocr.py` | `ocr` | Extracts text and numbers from images using PaddleOCR-VL and registers transcriptions for Python calculations. |
| `Depth_Estimation_Tool` | `openvlharness/capabilities/depth.py` | `depth_estimation` | Computes per-pixel metric depth (float32 arrays in meters) and colorized depth visualizations. |
| `Camera_Trajectory_Tool` | `openvlharness/capabilities/camera_pose.py` | `camera_trajectory` | Estimates relative camera motion, intrinsics, extrinsics, and bird's-eye-view trajectories across ordered images. |
| `Zoom_In_Tool` | `openvlharness/capabilities/zoom.py` | `zoom_in_image_by_bbox` | Crops and registers an image region specified by normalized 0–1000 bounding boxes for close inspection. |
| `Text_Search_Tool` | `openvlharness/capabilities/text_search.py` | `serper_text_search` | Performs intelligent text routing across web, images, news, scholar, maps, places, shopping, and patents. |
| `Image_Search_Tool` | `openvlharness/capabilities/image_search.py` | `serper_image_search` | Executes Google Lens reverse image search to identify visual subjects and find source URLs. |
| `Webpage_Visit_Tool` | `openvlharness/capabilities/web_visit.py` | `serper_webpage_visit` | Scrapes up to five URLs via Serper and extracts goal-directed summaries and evidence snippets. |
| `Python_Coding_Agent_Tool` | `openvlharness/capabilities/coding.py` | `python_coding_agent` | Generates and locally executes Python code over stored memory bindings in a sandboxed subprocess. |

Sources: `openvlharness/capabilities/grounding.py:1-115`, `openvlharness/capabilities/ocr.py:1-118`, `openvlharness/capabilities/depth.py:1-180`, `openvlharness/capabilities/camera_pose.py:1-169`, `openvlharness/capabilities/zoom.py:1-115`, `openvlharness/capabilities/text_search.py:1-162`, `openvlharness/capabilities/image_search.py:1-163`, `openvlharness/capabilities/web_visit.py:1-149`, `openvlharness/capabilities/coding.py:1-174`

---

## Argument Resolution and Image Handling

Before tool arguments reach remote or local backends, the capability layer intercepts arguments to resolve runtime image identifiers. The helper module `openvlharness/capabilities/_images.py` scans nested argument structures for singular (`*_id`) and plural (`*_ids`) image reference keys.

```mermaid
graph TD
    A["MainAgent_Turn"] --> B["BaseCapability_Execute"]
    B --> C["_resolve_image_ids_in_args"]
    C --> D{"Key_Type"}
    D -->|"_is_image_id_key"| E["resolve_registry_image_data_url"]
    D -->|"_is_image_ids_key"| F["resolve_registry_image_data_url_batch"]
    E --> G["Inject_Base64_Data_URL"]
    F --> G
    G --> H["Backend_Service_Dispatch"]

    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Argument resolution bridging agent image references to base64 payloads.*

Functions such as `_resolve_image_ids_in_args` mutate argument dictionaries in place, swapping out abstract identifiers like `input_image_1` or `tool_generated_image_1` with valid data URLs or base64 streams retrieved from the active `ImagesState` registry. Unresolved references generate structured error dictionaries containing available image IDs to assist agent recovery.

Sources: `openvlharness/capabilities/_images.py:34-170`

---

## Evidence Rendering and Output Processing

When a backend returns execution results, capabilities convert raw payloads into multimodal evidence structures (`user_message`) injected back into the MLLM's context window. Each capability implements a `process_tool_output` function or delegates to shared renderers.

```mermaid
graph TD
    A["Backend_Execute_Result"] --> B["Capability_process_tool_output"]
    B --> C["_recover_text_with_url_refs"]
    C --> D["_substitute_placeholders"]
    D --> E["Interleave_Image_Parts"]
    E --> F["Construct_User_Message"]
    F --> G["Agent_Context_Window"]

    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Data flow from raw execution payload to structured multimodal user message.*

For instance, `Text_Search_Tool` and `Image_Search_Tool` replace internal multimodal placeholders (`__MULTIMODAL_IMG_REF_PLACEHOLDER__`) with bracketed image references (e.g., `[tool_generated_image_1]`) and interleave text blocks with binary image parts [openvlharness/capabilities/text_search.py:33-121, openvlharness/capabilities/image_search.py:13-127]. Spatial and coding tools format numerical arrays, bounding box lists, and execution logs into readable markdown code blocks [openvlharness/capabilities/coding.py:35-77, openvlharness/capabilities/grounding.py:115-159].

Sources: `openvlharness/capabilities/text_search.py:16-121`, `openvlharness/capabilities/image_search.py:16-127`, `openvlharness/capabilities/coding.py:35-77`, `openvlharness/capabilities/grounding.py:115-159`

---

## Public Schemas and Schema Stability Fixtures

All nine capabilities expose OpenAI-compatible function definitions under their `PUBLIC_SCHEMA` attributes. These schemas enforce strict parameter typing, description strings, and `additionalProperties: false` rules where applicable.

To guarantee backward compatibility and prevent unintended drift in prompt tool signatures, OpenVLHarness maintains test fixtures under `tests/fixtures/capabilities/public_schemas.json`.

```json
[
  {
    "type": "function",
    "function": {
      "name": "OCR_Tool",
      "description": "Extract readable text from an image...",
      "parameters": {
        "type": "object",
        "properties": {
          "image_id": {
            "type": "string",
            "description": "A runtime image ID from Environment Update messages..."
          }
        },
        "required": []
      }
    }
  }
]
```

Automated test suites compare active capability schemas against these stability fixtures during CI runs, ensuring that model tool-use interfaces remain stable across releases.

Sources: `tests/fixtures/capabilities/public_schemas.json:1-141`, `openvlharness/capabilities/ocr.py:61-81`

---

# Page: Model Services and Adapters

# Model Services and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [openvlharness/services/model_registry.yaml](openvlharness/services/model_registry.yaml)
- [openvlharness/services/models.py](openvlharness/services/models.py)
- [tests/evaluation/test_per_example_real_reporting.py](tests/evaluation/test_per_example_real_reporting.py)
- [tests/evaluation/test_raw_trace_reporting.py](tests/evaluation/test_raw_trace_reporting.py)
- [tests/evaluation/test_run_identity.py](tests/evaluation/test_run_identity.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_raw_trace.py](tests/test_raw_trace.py)
- [tests/test_registry.py](tests/test_registry.py)

</details>



## Purpose and Scope
This page details the model abstraction layer in `OpenVLHarness`, covering model registry definitions, adapter patterns for diverse API protocols, auxiliary execution services, context token management policies, tool-call normalization, and deterministic raw trace export mechanisms.

---

## 1. Model Registry and Profiles (`model_registry.yaml`)

The model registry (`openvlharness/services/model_registry.yaml`) defines precise execution profiles for all supported orchestrators and auxiliary models. Provider behavior is explicit rather than inferred via string prefixes. Profiles use YAML merge templates (`*qwen3_vl_instruct` and `*openai_responses`) to enforce consistent configurations across family variants [openvlharness/services/model_registry.yaml:1-26].

Loading a profile [openvlharness/services/models.py:30-53] validates the alias against registered entries, providing structured error suggestions for typos or exact served IDs:

```yaml
templates:
  qwen3_vl_instruct: &qwen3_vl_instruct
    prompt_bundle: v8_instruct
    adapter: chat_completions
    final_answer: answer_tag
    context_policy: qwen_tokenizer
    extra_final_request: true
    continue_empty_answer: true
    append_final_message: false
    context_error_fallback: true
    allowed_options: [max_tokens, temperature, top_p, top_k,
      repetition_penalty, presence_penalty, return_token_ids]
```
[openvlharness/services/model_registry.yaml:4-15]

### Diagram: Model Registry & Profile Resolution

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Agent Config"] --> B["Config Alias (e.g., qwen3-vl-8b-instruct)"]
    end
    subgraph "CodeEntitySpace"
        B --> C["load_profile(alias)<br/>openvlharness/services/models.py:30"]
        C --> D["model_registry.yaml<br/>openvlharness/services/model_registry.yaml:1"]
        D --> E["ModelAdapter<br/>openvlharness/services/models.py:145"]
        E --> F["Exact model_id sent to server"]
    end
```
**Sources:** `openvlharness/services/models.py:30-53`, `openvlharness/services/model_registry.yaml:1-26`

---

## 2. ModelAdapter Implementation and Protocols

`ModelAdapter` bridges agent loops to model backends by supporting two distinct API protocols: `chat_completions` (OpenAI-compatible endpoints like vLLM and Kimi) and `responses` (OpenAI native responses API for reasoning models like GPT-5 and GPT-6) [docs/models.md:16-24, openvlharness/services/models.py:145].

### Protocol Properties & Enforcement
- **Allowed Options Validation:** `ModelAdapter` strictly verifies that request options match the profile's `allowed_options` list before making any HTTP connection [tests/test_models.py:32-51].
- **Output Budget Management:** When `max_tokens` is omitted, the adapter defaults to `4096` tokens for local context reservation and wire formatting (`max_tokens` for chat completions, `max_output_tokens` for responses) [docs/models.md:66-69, tests/test_models.py:92-107].

### Diagram: ModelAdapter Request Lifecycle

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G["Agent Turn Loop"] --> H["Generate Payload Request"]
    end
    subgraph "CodeEntitySpace"
        H --> I["ModelAdapter.payload()<br/>openvlharness/services/models.py"]
        I --> J["Protocol Check:<br/>chat_completions vs responses"]
        J --> K["Allowed Options Filtering<br/>tests/test_models.py:32"]
        K --> L["requests.post() with Exponential Backoff<br/>openvlharness/services/http.py"]
    end
```
**Sources:** `openvlharness/services/models.py:145`, `tests/test_models.py:32-107`, `openvlharness/services/http.py:1`

---

## 3. AuxiliaryModel Service

`AuxiliaryModel` handles dedicated multimodal search summarization and webpage evidence extraction. Every preset relies on `Qwen3-VL-8B-Instruct` for this auxiliary role, irrespective of the orchestrator backbone [docs/models.md:6-9].

Initialized with a registered model profile, `AuxiliaryModel` configures an underlying OpenAI SDK client with default transient error retry budgets (`max_retries=2`):

```python
class AuxiliaryModel:
    def __init__(self, config):
        self.adapter = ModelAdapter({"retry": 2, **config})
        ...
        self.client = OpenAI(base_url=base, api_key=self.api_key or "empty",
                             timeout=Timeout(self.adapter.timeout, connect=5), max_retries=self.adapter.retry)
```
[openvlharness/services/models.py:75-97]

**Sources:** `docs/models.md:3-9`, `openvlharness/services/models.py:75-142`

---

## 4. Context Management and Compaction

Context length validation enforces hard safety margins before any tokenizer loading or inference execution takes place [docs/models.md:71-76]. 

- **Token Margin:** Defined globally as `_CONTEXT_TOKEN_MARGIN = 512` tokens [openvlharness/services/models.py:16].
- **Validation Rule:** When `agent.max_context_length` is specified, it must strictly exceed the orchestrator's effective `max_tokens` plus the 512-token safety margin [docs/models.md:71-73].
- **Policies:** Profiles specify either `qwen_tokenizer` or `provider_enforced` context policies, determining how context compaction and token truncation are handled [openvlharness/services/model_registry.yaml:9,20].

**Sources:** `docs/models.md:64-76`, `openvlharness/services/models.py:16`, `openvlharness/services/model_registry.yaml:9`

---

## 5. Tool-Call Normalization & Response Parsing

The framework normalizes structured tool calls across diverse server backends.
- **Qwen ChatML & Hermes Parser:** Qwen models rely on custom tool tags (`<tool_call>...</tool_call>`) handled via chat templates and parsed into standard tool invocations [docs/models.md:115].
- **OpenAI Responses & Chat Completions:** Native function calling structures are converted and verified against tool schemas.
- **Failure Rendering:** `failure_text(payload)` normalizes tool error envelopes into clean, model-visible strings containing error codes and messages [openvlharness/services/models.py:19-28].

**Sources:** `openvlharness/services/models.py:19-28`, `docs/models.md:115`

---

## 6. Raw Trace Export (Qwen Only)

Passing `--save-raw-trace` to `openvlharness-eval` with the `qwen3-vl-8b-instruct` profile activates raw trace export capabilities [docs/models.md:80-84]. 

### Export Implementation Requirements
- **Profile Restriction:** Restricted exclusively to `qwen3-vl-8b-instruct` using `require_raw_trace_profile(alias)` [openvlharness/services/models.py:55-72].
- **Pinned Tokenizer:** Pins tokenizer revision `0c351dd01ed87e9c1b53cbc748cba10e6187ff3b` to guarantee deterministic offline tokenization and decoding [docs/models.md:94-95, openvlharness/services/model_registry.yaml:34].
- **Data Capture:** Records `prompt_token_ids` and `choices[0].token_ids` from vLLM-compatible server responses, reconstructing Qwen ChatML logs, tool calls, and image references under `raw_traces/` [docs/models.md:96-104, tests/test_raw_trace.py:50-68].

### Diagram: Raw Trace Export Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        M["CLI Flag: --save-raw-trace"] --> N["Evaluate Sample"]
    end
    subgraph "CodeEntitySpace"
        N --> O["require_raw_trace_profile()<br/>openvlharness/services/models.py:55"]
        O --> P["ModelAdapter._tokenizer<br/>(Pinned Revision: 0c351dd0...)<br/>tests/test_raw_trace.py:127"]
        P --> Q["Capture prompt_token_ids & token_ids<br/>tests/test_raw_trace.py:61"]
        Q --> R["write_raw_trace_jsons()<br/>evaluation_kit/utils/reporting_utils.py"]
        R --> S["Persist raw_traces/<task_id>.json & images/"]
    end
```
**Sources:** `docs/models.md:78-114`, `openvlharness/services/models.py:55-72`, `openvlharness/services/model_registry.yaml:34`, `tests/test_raw_trace.py:50-139`

---

# Page: Tool Router and Services

# Tool Router and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/scripts/README.md](evaluation_kit/dataset/scripts/README.md)
- [openvlharness/bootstrap.py](openvlharness/bootstrap.py)
- [openvlharness/services/degradation.py](openvlharness/services/degradation.py)
- [openvlharness/services/server.py](openvlharness/services/server.py)
- [openvlharness/services/tools/README.md](openvlharness/services/tools/README.md)
- [openvlharness/services/tools/camera_trajectory/README.md](openvlharness/services/tools/camera_trajectory/README.md)
- [openvlharness/services/tools/depth_estimation/README.md](openvlharness/services/tools/depth_estimation/README.md)
- [openvlharness/services/tools/ocr/README.md](openvlharness/services/tools/ocr/README.md)
- [openvlharness/services/tools/python_coding_agent/tool.py](openvlharness/services/tools/python_coding_agent/tool.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_offline_guard.py](tests/test_offline_guard.py)
- [tests/test_security_boundaries.py](tests/test_security_boundaries.py)
- [tests/test_services.py](tests/test_services.py)

</details>



The tool router and services layer of OpenVLHarness provides a unified FastAPI-based execution gateway (`[openvlharness/services/server.py:1-130]`). It decouples the main agent runtime from heavy GPU-backed perception models, external search APIs, and local code executors. The router manages thread-pooled concurrency, process-wide degradation telemetry, and strict security boundaries to ensure robust multimodal tool orchestration.

---

## Architecture and Overview

The tool router (`[openvlharness/services/server.py:76-130]`) initializes a FastAPI application from an agent system configuration. It instantiates requested tool wrappers, enforces backend-specific semaphore limits, and exposes public discovery endpoints (`/health`, `/tools`, `/llm-schema`, `/env`, and `/backend-status`) (`[openvlharness/services/server.py:131-155]()`).

```mermaid
graph TD
    A["MainAgent"] -->|"ToolClient.execute()"| B["FastAPI App (openvlharness/services/server.py)"]
    B --> C["BACKEND_GROUPS (openvlharness/services/server.py)"]
    C --> D["Perception Backends (sam3, dino, ocr, depth)"]
    C --> E["Search & Web Backends (serper_*)"]
    C --> F["Coding Agent (python_coding_agent)"]
    
    subgraph "Server State"
        B --> G["Semaphore Limits (DEFAULT_LIMITS)"]
        B --> H["Degradation Telemetry (openvlharness/services/degradation.py)"]
    end
```
*Sources: [openvlharness/services/server.py:22-130](), [openvlharness/services/degradation.py:1-42]()*

---

## Backend Groups and Concurrency Limits

To prevent resource exhaustion across parallel inference tasks, the router groups tools into distinct backend categories governed by process-level semaphores (`[openvlharness/services/server.py:22-30]()`). 

| Backend Group | Managed Capabilities | Default Concurrency Limit (`DEFAULT_LIMITS`) |
| --- | --- | --- |
| `depth` | `depth_estimation`, `camera_trajectory` | `1` |
| `sam3` | `sam3_segment` | `1` |
| `dino` | `grounding_dino` | `2` |
| `ocr` | `ocr` | `10` |
| `webpage` | `serper_webpage_visit` | `8` |
| `search` | `serper_text_search`, `serper_image_search` | `4` |
| `coding` | `python_coding_agent` | `10` |

For details on configuration and deployment requirements, see the tool deployment guide (`[openvlharness/services/tools/README.md:1-75]()`).

*Sources: [openvlharness/services/server.py:22-30](), [openvlharness/services/tools/README.md:62-70]()*

---

## Child Pages & Sub-Topics

The following child sections cover individual tool backends, execution environments, and reliability mechanics in detail:

- **[Perception Tools (SAM3, GroundingDINO, OCR, Depth, Camera Trajectory, Zoom)](#3.1)** — Covers GPU-backed perception backends, raw server wrappers, installation scripts (`install.sh`), visualization helpers (Matplotlib bird's-eye views), and spatial interpretation.
- **[Search and Web Tools (Serper)](#3.2)** — Covers `SerperClient` infrastructure, text search, image search (Lens) with multimodal reranking, and webpage extraction with anti-bot handling.
- **[Image Upload and Hosting](#3.3)** — Covers `upload_image_bytes` providers (GCS/S3/local), content-hash deduplication, the `image_host` FastAPI service, and public URL reachability verifications.
- **[Python Coding Agent and Local Executor](#3.4)** — Covers the code-generating sub-agent (`[openvlharness/services/tools/python_coding_agent/tool.py:1-159]()`), the rich data catalog of bindings, and the sandboxed subprocess execution engine.
- **[Reliability: Retries, Degradation, and Security Boundaries](#3.5)** — Covers exponential backoff policies, degradation telemetry counters (`[openvlharness/services/degradation.py:24-43]()`), `/backend-status` inspection, and strict argument whitelisting preventing untrusted overrides of internal infrastructure parameters.

---

## Degradation Telemetry

When downstream components fail gracefully (e.g., a summarizer times out and a tool falls back to raw text results), the event is invisible to HTTP status codes. OpenVLHarness tracks these occurrences using process-wide monotonic degradation counters (`[openvlharness/services/degradation.py:1-42]()`). 

```mermaid
graph TD
    A["Tool Execution"] -->|"Component Timeout / Fallback"| B["degradation.record(kind, tool, reason)"]
    B --> C["_COUNTS & _LAST Dicts (degradation.py)"]
    C --> D["GET /backend-status Endpoint (server.py)"]
```
*Sources: [openvlharness/services/degradation.py:1-42](), [openvlharness/services/server.py:154-155]()*

*Sources: [openvlharness/services/server.py:1-155](), [openvlharness/services/degradation.py:1-49](), [openvlharness/services/tools/README.md:1-108]() *

---

# Page: Perception Tools (SAM3, GroundingDINO, OCR, Depth, Camera Trajectory, Zoom)

# Perception Tools (SAM3, GroundingDINO, OCR, Depth, Camera Trajectory, Zoom)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/scripts/README.md](evaluation_kit/dataset/scripts/README.md)
- [openvlharness/services/tools/README.md](openvlharness/services/tools/README.md)
- [openvlharness/services/tools/camera_trajectory/README.md](openvlharness/services/tools/camera_trajectory/README.md)
- [openvlharness/services/tools/camera_trajectory/interpret.py](openvlharness/services/tools/camera_trajectory/interpret.py)
- [openvlharness/services/tools/camera_trajectory/tool.py](openvlharness/services/tools/camera_trajectory/tool.py)
- [openvlharness/services/tools/depth_estimation/README.md](openvlharness/services/tools/depth_estimation/README.md)
- [openvlharness/services/tools/depth_estimation/server.py](openvlharness/services/tools/depth_estimation/server.py)
- [openvlharness/services/tools/depth_estimation/tool.py](openvlharness/services/tools/depth_estimation/tool.py)
- [openvlharness/services/tools/grounding_dino/tool.py](openvlharness/services/tools/grounding_dino/tool.py)
- [openvlharness/services/tools/image_utils.py](openvlharness/services/tools/image_utils.py)
- [openvlharness/services/tools/ocr/README.md](openvlharness/services/tools/ocr/README.md)
- [openvlharness/services/tools/ocr/tool.py](openvlharness/services/tools/ocr/tool.py)
- [openvlharness/services/tools/sam3_segment/environment-sam3.yml](openvlharness/services/tools/sam3_segment/environment-sam3.yml)
- [openvlharness/services/tools/sam3_segment/tool.py](openvlharness/services/tools/sam3_segment/tool.py)
- [openvlharness/services/tools/sam3_segment/viz/visualizer.py](openvlharness/services/tools/sam3_segment/viz/visualizer.py)

</details>



## Purpose and Scope

This page documents the GPU-backed perception backends, HTTP servers, client wrapper tools, install procedures, visualization helpers, and geometric interpretation modules provided by OpenVLHarness. The perception layer handles visual parsing tasks including object segmentation (SAM3), text-conditioned bounding-box detection (GroundingDINO), optical character recognition (PaddleOCR-VL), monocular metric depth estimation (DA3), and multi-view camera pose trajectory reconstruction (DA3 pose + `interpret.py`). 

The architecture separates the central tool router host (which requires no GPU) from raw model worker processes (which host PyTorch, vLLM, and heavy vision backends).

Sources: `openvlharness/services/tools/README.md:1-109`

---

## 1. Perception Backend Infrastructure & Server Architecture

OpenVLHarness decouples the main router from raw model processes via FastAPI wrappers. The router client forwards image bytes after resolving runtime handles (e.g., `input_image_N` or tool-generated image identifiers) into multipart HTTP requests.

### Service Port and Timeout Registry

| Service | Default Port | Router-to-Raw Timeout | Implementation Module / Guide |
| --- | --- | --- | --- |
| SAM3 Segmentation | 8086 | 300 seconds | `openvlharness/services/tools/sam3_segment/` |
| DA3 Depth & Pose | 8087 | Depth: 120s, Pose: 300s | `openvlharness/services/tools/depth_estimation/server.py:1-223` |
| PaddleOCR-VL | 8085 | 600 seconds | `openvlharness/services/tools/ocr/` |
| GroundingDINO | 8084 | 120 seconds | `openvlharness/services/tools/grounding_dino/tool.py:1-149` |

Sources: `openvlharness/services/tools/README.md:60-70`, `openvlharness/services/tools/depth_estimation/server.py:1-29`

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    sub5 -->|UserQuery| sub6
    
    sub6 --> Router["FastAPI Tool Router\nopenvlharness.services.server"]
    Router -->|POST /v1/depth| DepthTool["Depth_Estimation_Tool\nopenvlharness/services/tools/depth_estimation/tool.py"]
    Router -->|POST /v1/grounding_dino| DinoTool["GroundingDINO_Tool\nopenvlharness/services/tools/grounding_dino/tool.py"]
    Router -->|POST /v1/pose| CamTool["Camera_Trajectory_Tool\nopenvlharness/services/tools/camera_trajectory/tool.py"]
    
    DepthTool --> DepthServer["DA3 FastAPI Server\nopenvlharness/services/tools/depth_estimation/server.py"]
    CamTool --> DepthServer
    
    Sources["Sources: openvlharness/services/tools/README.md, openvlharness/services/tools/depth_estimation/server.py"]
```
*Figure 1: Natural language requests map through the router to concrete tool classes and FastAPI server endpoints.*

Sources: `openvlharness/services/tools/README.md:34-42`, `openvlharness/services/tools/depth_estimation/server.py:103-174`

---

## 2. SAM3 Segmentation and Visual Grounding

The SAM3 backend provides pixel-level segmentation masks and visual grounding. It operates via a dedicated FastAPI wrapper listening on port `8086`.

* **Client Tool**: Implemented as part of visual grounding capabilities.
* **Environment**: Requires a dedicated conda environment running Python 3.10 and PyTorch.
* **License Note**: `sam3_segment/viz/` is adapted from upstream SAM 3 sources and distributed under the SAM License, distinct from the core MIT license of OpenVLHarness.

Sources: `openvlharness/services/tools/README.md:62-89`, `openvlharness/services/tools/sam3_segment/environment-sam3.yml:1-11`

---

## 3. GroundingDINO Text-Conditioned Object Detection

`GroundingDINO_Tool` provides text-guided object detection, producing pixel coordinates and normalized bounding boxes without generating masks.

### Implementation and Execution Flow

The tool class `GroundingDINO_Tool` is defined in `openvlharness/services/tools/grounding_dino/tool.py:38-76`. It accepts either a local `image_path` or a base64-encoded `image_base64` string alongside a text `query`.

```python
# Validation check in GroundingDINO_Tool.execute
if not query:
    raise ToolArgumentError("query is required")
if not image_path and not image_base64:
    raise ToolArgumentError("image_path or image_base64 is required")
```
Sources: `openvlharness/services/tools/grounding_dino/tool.py:104-107`

The tool posts multipart files and form parameters (`box_threshold=0.4`, `text_threshold=0.3`) to the endpoint `/v1/grounding_dino`:

```python
resolved_server_url = (
    server_url or os.getenv("GROUNDING_DINO_SERVER_URL", DEFAULT_SERVER_URL)
).rstrip("/")
endpoint = f"{resolved_server_url}/v1/grounding_dino"
```
Sources: `openvlharness/services/tools/grounding_dino/tool.py:113-116`

Sources: `openvlharness/services/tools/grounding_dino/tool.py:1-149`

---

## 4. PaddleOCR-VL Text Recognition Service

The PaddleOCR-VL backend uses a dedicated vLLM server running the Hugging Face `PaddlePaddle/PaddleOCR-VL-1.5` checkpoint.

* **Server Endpoint**: Standard vLLM OpenAI-compatible `/v1/chat/completions` endpoint accessed on port `8085`.
* **Preprocessing**: The router wrapper applies EXIF transposition, RGB conversion, and PNG encoding before transmission.
* **Fixed Parameters**: The wrapper enforces prompt `"OCR:"`, temperature `0`, `max_tokens=2048`, `repetition_penalty=1.05`, and a 600-second timeout.
* **Output Format**: Returns a JSON dictionary containing extracted `text` and `model_id`.

Sources: `openvlharness/services/tools/ocr/README.md:1-50`

---

## 5. DA3 Depth Estimation & Camera Trajectory Services

Monocular depth and multi-view camera trajectories are powered by Depth Anything 3 (`DA3NESTED-GIANT-LARGE`).

### Depth Estimation (`Depth_Estimation_Tool`)

`Depth_Estimation_Tool` invokes `POST /v1/depth` on the DA3 server (`openvlharness/services/tools/depth_estimation/server.py:103-164`). 

```python
@app.post("/v1/depth")
async def depth(
    image: UploadFile = File(...),
    colormap: str = Form(COLORMAP_DEFAULT),
):
    payload = await image.read()
    pil_image = Image.open(io.BytesIO(payload)).convert("RGB")
    process_res = max(pil_image.size)
    prediction = MODEL.inference([pil_image], process_res=process_res)
    depth_map = prediction.depth[0]  # [H, W] float32
```
Sources: `openvlharness/services/tools/depth_estimation/server.py:103-133`

The service returns base64-encoded float32 metric depth (`depth_meters_b64`), colorized PNG visualizations (`depth_map_base64` using `inferno` or `grayscale`), camera intrinsics, and extrinsics.

Sources: `openvlharness/services/tools/depth_estimation/tool.py:1-153`, `openvlharness/services/tools/depth_estimation/server.py:1-164`

### Camera Trajectory & Motion Interpretation (`Camera_Trajectory_Tool`)

`Camera_Trajectory_Tool` (`openvlharness/services/tools/camera_trajectory/tool.py`) calls `POST /v1/pose` on the DA3 server for ordered sequences of two or more images.

```mermaid
graph TD
    sub7["NaturalLanguageSpace"]
    sub8["CodeEntitySpace"]

    sub7 -->|UserQueryAcrossFrames| sub8
    sub8 --> Tool["Camera_Trajectory_Tool\nopenvlharness/services/tools/camera_trajectory/tool.py"]
    Tool -->|POST /v1/pose| Server["DA3 FastAPI Server\nopenvlharness/services/tools/depth_estimation/server.py"]
    Server -->|Extrinsics / Intrinsics| Interpret["interpret_camera_trajectory\nopenvlharness/services/tools/camera_trajectory/interpret.py"]
    Interpret -->|Delta Vectors / Yaw / Pitch| ModelMsg["Model-Facing Text Summary & BEV Map"]

    Sources["Sources: openvlharness/services/tools/camera_trajectory/tool.py, openvlharness/services/tools/camera_trajectory/interpret.py"]
```
*Figure 2: Multi-view camera trajectory execution pipeline mapping natural language movement queries to geometric interpretation code entities.*

Sources: `openvlharness/services/tools/camera_trajectory/tool.py:1-132`, `openvlharness/services/tools/camera_trajectory/interpret.py:110-174`

Geometric interpretation is performed by `interpret_camera_trajectory` in `openvlharness/services/tools/camera_trajectory/interpret.py:110-174`. It adopts the OpenCV / DA3 convention:
* $+X = \text{right}$
* $+Y = \text{down}$
* $+Z = \text{forward}$

Camera centers are computed from world-to-camera matrices via `-R.T @ t`:
```python
def camera_center_from_w2c(extrinsic: np.ndarray) -> np.ndarray:
    """Return the world-space camera center -R.T @ t from a world-to-camera matrix."""
    extrinsic = np.asarray(extrinsic, dtype=np.float32)
    R = extrinsic[:3, :3]
    t = extrinsic[:3, 3]
    return -R.T @ t
```
Sources: `openvlharness/services/tools/camera_trajectory/interpret.py:32-37`

Sources: `openvlharness/services/tools/camera_trajectory/interpret.py:1-181`, `openvlharness/services/tools/camera_trajectory/tool.py:1-161`

---

## 6. Image Utilities, Cropping, and Zooming Pipeline

Tool backends share robust image handling functions defined in `openvlharness/services/tools/image_utils.py`.

### Key Utility Functions

* `decode_base64_image_data(image_base64)`: Decodes raw base64 or data URLs (`data:image/...;base64,...`) into raw bytes and optional MIME types (`[openvlharness/services/tools/image_utils.py:23-56]()`).
* `infer_image_content_type_and_extension(image_bytes)`: Validates image headers against supported formats (JPEG, PNG, WEBP, GIF, BMP, TIFF) (`[openvlharness/services/tools/image_utils.py:59-88]()`).
* `resolve_image_input(image_path, image_base64, image_label)`: Enforces mutual exclusivity between file paths and base64 payloads, loading valid sources as RGB `PIL.Image` objects (`[openvlharness/services/tools/image_utils.py:99-114]()`).
* `coerce_xyxy(coords, width, height, coords_type)`: Clamps and converts bounding boxes from either `normalized_xyxy` (Qwen-style 0–1000 scale) or `pixel_xyxy` into integer pixel coordinates `(left, top, right, bottom)` for cropping and zooming operations (`[openvlharness/services/tools/image_utils.py:123-164]()`).

```python
def coerce_xyxy(coords, width, height, coords_type):
    if coords is None or len(coords) != 4:
        raise ValueError("coords must be a list of four values")
    x1, y1, x2, y2 = [float(value) for value in coords]
    if coords_type == "normalized_xyxy":
        x1 = clamp(x1, 0.0, 1000.0) / 1000.0 * width
        x2 = clamp(x2, 0.0, 1000.0) / 1000.0 * width
        y1 = clamp(y1, 0.0, 1000.0) / 1000.0 * height
        y2 = clamp(y2, 0.0, 1000.0) / 1000.0 * height
    elif coords_type == "pixel_xyxy":
        x1 = clamp(x1, 0.0, float(width))
        x2 = clamp(x2, 0.0, float(width))
        y1 = clamp(y1, 0.0, float(height))
        y2 = clamp(y2, 0.0, float(height))
    ...
```
Sources: `openvlharness/services/tools/image_utils.py:123-154`

Sources: `openvlharness/services/tools/image_utils.py:1-165`

---

# Page: Search and Web Tools (Serper)

# Search and Web Tools (Serper)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openvlharness/services/tools/http_utils.py](openvlharness/services/tools/http_utils.py)
- [openvlharness/services/tools/serper_common.py](openvlharness/services/tools/serper_common.py)
- [openvlharness/services/tools/serper_image_search/tool.py](openvlharness/services/tools/serper_image_search/tool.py)
- [openvlharness/services/tools/serper_text_search/README.md](openvlharness/services/tools/serper_text_search/README.md)
- [openvlharness/services/tools/serper_text_search/tool.py](openvlharness/services/tools/serper_text_search/tool.py)
- [openvlharness/services/tools/serper_webpage_visit/README.md](openvlharness/services/tools/serper_webpage_visit/README.md)
- [openvlharness/services/tools/serper_webpage_visit/tool.py](openvlharness/services/tools/serper_webpage_visit/tool.py)
- [tests/test_degradation_counters.py](tests/test_degradation_counters.py)
- [tests/test_image_host_reachability.py](tests/test_image_host_reachability.py)
- [tests/test_serper_account_level.py](tests/test_serper_account_level.py)
- [tests/test_serper_image_search_empty_retry.py](tests/test_serper_image_search_empty_retry.py)
- [tests/test_serper_request_error_body.py](tests/test_serper_request_error_body.py)

</details>



## Purpose and Scope

This page documents the Serper-backed web and search infrastructure in `OpenVLHarness`. This subsystem equips multimodal large language models (MLLMs) with real-time text search, multi-endpoint web search (news, scholar, patents, images, etc.), Google Lens reverse image search with multimodal reranking, and webpage scraping with LLM-driven structured extraction. It handles API authentication, exponential backoff retries, account-level failure detection, transient empty-result handling, and public image hosting verification.

Sources: `openvlharness/services/tools/serper_common.py:1-176]`, `openvlharness/services/tools/serper_text_search/README.md:1-69]()`

---

## SerperClient Infrastructure and API Key Management

The core API communication layer is built around `SerperClient` and utility functions located in `openvlharness/services/tools/serper_common.py`. 

### Key Classes and Functions
* `get_serper_api_key()`: Loads the API key from the `SERPER_API_KEY` environment variable or falls back to reading from `SERPER_API_KEY_FILE` [openvlharness/services/tools/serper_common.py:54-76]().
* `SerperClient`: Thin HTTP wrapper managing requests to `https://google.serper.dev` and `https://scrape.serper.dev`.
* `SerperRequestError`: A structured exception carrying HTTP status codes, transient flags, attempt counts, and truncated provider response bodies [openvlharness/services/tools/serper_common.py:91-135]().
* `is_account_level_failure()`: Detects whether a 4xx error stems from exhausted credits, invalid keys, or billing issues rather than a malformed request [openvlharness/services/tools/serper_common.py:155-158]().

### Diagram: Serper Tool Subsystem & Execution Flow

```mermaid
graph TD
    A["AgentToolRouter"] --> B["Text_Search_Tool"]
    A --> C["Image_Search_Tool"]
    A --> D["Webpage_Visit_Tool"]
    
    B --> E["SerperClient"]
    C --> E
    D --> F["SerperClient.scrape"]
    
    E --> G["google.serper.dev"]
    F --> H["scrape.serper.dev"]
    
    E --> I["AuxiliaryModel Summary / Rerank"]
    C --> I
    D --> I
    
    I --> J["degradation.record"]
```
Sources: `openvlharness/services/tools/serper_common.py:35-135]`, `openvlharness/services/tools/serper_text_search/tool.py:1-25]()`

---

## Text Search (`Text_Search_Tool`)

`Text_Search_Tool` exposes search capabilities across eight endpoints (`search`, `images`, `news`, `scholar`, `maps`, `places`, `shopping`, `patents`) [openvlharness/services/tools/serper_text_search/tool.py:41-51]().

### Summarization and Reranking Contract
Raw search outputs are passed to an auxiliary language model governed by `TEXT_SEARCH_SUMMARIZE_SYSTEM_PROMPT` [openvlharness/services/tools/serper_text_search/tool.py:89-107](). The prompt enforces a strict JSON output schema containing:
* `kept_indices`: A list of 1-based original ranks for top-$K$ retained organic results. The downstream renderer injects these verbatim to ensure byte-for-byte URL and snippet integrity.
* `summary`: A 3–5 sentence prose paragraph synthesizing findings from *all* retrieved results (including culled ones).
* `no_results_justification`, `suggested_queries`, `suggested_next_actions`: Fallback metadata used when no results are sufficiently relevant.

Sources: `openvlharness/services/tools/serper_text_search/tool.py:1-127]()`

---

## Image Search & Google Lens with Multimodal Reranking (`Image_Search_Tool`)

`Image_Search_Tool` performs reverse image matching via Google Lens [openvlharness/services/tools/serper_image_search/tool.py:1-6]. Because Serper Lens requires a publicly reachable URL, inline image bytes must first be hosted.

### Empty 200 Handling and Retries
Google Lens occasionally returns HTTP 200 with an empty `organic` list for an image that successfully matches on subsequent calls [openvlharness/services/tools/serper_image_search/tool.py:37-48]. To prevent premature "NO VISUAL MATCHES" failures, the tool includes a specialized retry loop controlled by environment variables:
* `SEARCH_LENS_EMPTY_MAX_ATTEMPTS` (default: `4`) [openvlharness/services/tools/serper_image_search/tool.py:40-42]
* `SEARCH_LENS_EMPTY_BACKOFF_BASE_SEC` (default: `0.5`) [openvlharness/services/tools/serper_image_search/tool.py:43-45]

Sources: `openvlharness/services/tools/serper_image_search/tool.py:1-96]`, `tests/test_serper_image_search_empty_retry.py:1-134]()`

---

## Webpage Visit and Extraction (`Webpage_Visit_Tool`)

`Webpage_Visit_Tool` fetches up to five URLs per call via `SerperClient.scrape` [openvlharness/services/tools/serper_webpage_visit/tool.py:59-60]. 

### Extraction Pipeline
1. **Fetching & Sanitization**: Pages are fetched independently [openvlharness/services/tools/serper_webpage_visit/README.md:8-10] and truncated to `MAX_CONTENT_CHARS` (`120,000` characters) [openvlharness/services/tools/serper_webpage_visit/tool.py:60].
2. **LLM Extraction**: An auxiliary model processes the raw text against a user-supplied `goal` using `EXTRACTOR_SYSTEM_PROMPT` and `EXTRACTOR_PROMPT` [openvlharness/services/tools/serper_webpage_visit/tool.py:24-55].
3. **Structured Schema**: The model returns a JSON object containing `"rationale"`, `"evidence"`, and `"summary"` [openvlharness/services/tools/serper_webpage_visit/tool.py:49].
4. **Degradation Handling**: If the extraction LLM fails or returns invalid JSON, the tool logs a warning, records a degradation counter, and falls back gracefully to raw page text [tests/test_degradation_counters.py:59-88].

Sources: `openvlharness/services/tools/serper_webpage_visit/tool.py:1-144]`, `openvlharness/services/tools/serper_webpage_visit/README.md:1-12]()`

---

## Image Hosting and Verification Subsystem

Reverse image search requires publishing query images to a public endpoint so Serper Lens can ingest them [openvlharness/services/tools/serper_text_search/README.md:32-34].

### Diagram: Image Search, Upload, and Lens Verification Pipeline

```mermaid
graph TD
    A["Image_Search_Tool.execute"] --> B["upload_image_bytes"]
    B --> C{"IMAGE_UPLOAD_PROVIDER"}
    
    C -->|local| D["Local Temp Directory + image_host HTTP Server"]
    C -->|s3| E["AWS S3 Bucket Storage"]
    C -->|gcs| F["Google Cloud Storage Bucket"]
    
    D --> G["public_url_problem Verification Check"]
    E --> G
    F --> G
    
    G -->|Failure / Unreachable| H["degradation.record image_host:unreachable"]
    G -->|Success| I["SerperClient.lens Query"]
    
    I -->|Empty organic list| J["LENS_EMPTY_MAX_ATTEMPTS Retry Loop"]
    I -->|Valid Matches| K["AuxiliaryModel Rerank & Summarize"]
```
Sources: `openvlharness/services/tools/serper_text_search/README.md:26-60]`, `tests/test_image_host_reachability.py:1-162]()`

### Storage Providers & Verification
* **Local Provider**: Writes images to `IMAGE_UPLOAD_LOCAL_DIR` and serves them via `openvlharness.services.image_host` on port `8111`, paired with a tunnel (such as `cloudflared`) to expose `IMAGE_UPLOAD_PUBLIC_BASE_URL` [openvlharness/services/tools/serper_text_search/README.md:41-47].
* **Cloud Providers**: Supports AWS S3 (`IMAGE_UPLOAD_PROVIDER=s3`) and Google Cloud Storage (`IMAGE_UPLOAD_PROVIDER=gcs`) with content-hash based deduplication under `tool-uploads/` [openvlharness/services/tools/serper_text_search/README.md:37-39, 58-59].
* **Reachability Verification**: To distinguish between genuinely missing matches and dead tunnels or unreachable hosts, published URLs are fetched back and validated via `public_url_problem()` before querying Lens [tests/test_image_host_reachability.py:1-7].

Sources: `openvlharness/services/tools/serper_text_search/README.md:26-67]`, `tests/test_image_host_reachability.py:1-162]()`

---

# Page: Image Upload and Hosting

# Image Upload and Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openvlharness/services/image_host.py](openvlharness/services/image_host.py)
- [openvlharness/services/tools/image_upload_utils.py](openvlharness/services/tools/image_upload_utils.py)
- [openvlharness/services/tools/serper_text_search/README.md](openvlharness/services/tools/serper_text_search/README.md)
- [tests/test_image_host_reachability.py](tests/test_image_host_reachability.py)
- [tests/test_image_upload_local.py](tests/test_image_upload_local.py)

</details>



The purpose of this component is to publish query image bytes so that external APIs—specifically Google Lens via Serper—can retrieve them via public URLs during reverse image search [openvlharness/services/tools/image_upload_utils.py:1-6](). It abstracts storage backends (Google Cloud Storage, Amazon S3, or a local directory), enforces content-hash deduplication, provides a dedicated FastAPI server (`image_host`) for local deployments, and verifies public URL reachability to prevent silent search failures [openvlharness/services/tools/serper_text_search/README.md:32-55]().

---

## 1. Provider Architecture and Content-Hash Deduplication

Image publishing is controlled by the `IMAGE_UPLOAD_PROVIDER` environment variable, which accepts `"gcs"`, `"s3"`, or `"local"` [openvlharness/services/tools/image_upload_utils.py:22-24](). Regardless of the selected provider, images are identified by a deterministic SHA-256 content hash computed from their raw bytes [openvlharness/services/tools/image_upload_utils.py:45-47](). 

To avoid redundant cloud writes or disk operations, the module maintains a process-local cache (`_upload_cache`) mapping content hashes to tuples of `(url, timestamp)` [openvlharness/services/tools/image_upload_utils.py:39-43](). Because signed URLs typically expire after one hour, cache entries are set with a Time-To-Live (TTL) of 50 minutes (`_CACHE_TTL_SECONDS`), after which they are evicted [openvlharness/services/tools/image_upload_utils.py:40-42](). Blob names follow a standardized path structure under `tool-uploads/` using the content hash and file extension [openvlharness/services/tools/image_upload_utils.py:67-69]().

```mermaid
graph TD
    A["upload_image_bytes"] --> B["_content_hash"]
    B --> C{"_get_cached_url"}
    C -->|Hit & Unexpired| D["Return Cached URL"]
    C -->|Miss or Expired| E{"IMAGE_UPLOAD_PROVIDER"}
    E -->|gcs| F["_upload_gcs"]
    E -->|s3| G["_upload_s3"]
    E -->|local| H["_upload_local"]
    F --> I["_set_cached_url"]
    G --> I
    H --> I
    I --> D
```
*Sources: [openvlharness/services/tools/image_upload_utils.py:39-70]()*

---

## 2. Cloud Storage Providers (GCS and S3)

When configured for cloud environments, images are uploaded directly to object storage buckets with signed URLs generated on demand.

* **Google Cloud Storage (`_upload_gcs`)**: Requires `GOOGLE_APPLICATION_CREDENTIALS` (pointing to a service account JSON key) and `GCS_BUCKET_NAME` [openvlharness/services/tools/image_upload_utils.py:77-91](). It uses the `google-cloud-storage` client library [openvlharness/services/tools/image_upload_utils.py:80-80](), checks for object existence via `blob.exists()` to skip redundant uploads [openvlharness/services/tools/image_upload_utils.py:99-101](), and generates a GET signed URL expiring in one hour via `blob.generate_signed_url` [openvlharness/services/tools/image_upload_utils.py:103-104]().
* **Amazon S3 (`_upload_s3`)**: Requires `AWS_S3_BUCKET_NAME`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` (with an optional `AWS_S3_REGION`, defaulting to `us-east-1`) [openvlharness/services/tools/image_upload_utils.py:31-36](). It uses `boto3` [openvlharness/services/tools/image_upload_utils.py:115-115](), verifies object existence using `client.head_object` [openvlharness/services/tools/image_upload_utils.py:132-134](), uploads missing payloads via `client.put_object` [openvlharness/services/tools/image_upload_utils.py:135-140](), and generates a pre-signed URL via `client.generate_presigned_url` [openvlharness/services/tools/image_upload_utils.py:142-146]().

Sources: [openvlharness/services/tools/image_upload_utils.py:74-147]()

---

## 3. Local Storage and the FastAPI Image Host

When `IMAGE_UPLOAD_PROVIDER=local`, query images are written to a designated local directory (`IMAGE_UPLOAD_LOCAL_DIR`) [openvlharness/services/tools/serper_text_search/README.md:37-43](). 

### The `image_host` FastAPI Application
To serve these files publicly for Serper Lens, `openvlharness.services.image_host` provides a lightweight, read-only FastAPI service [openvlharness/services/image_host.py:1-6](). 
* **Security Guardrails**: The application disables interactive documentation endpoints (`docs_url=None`, `redoc_url=None`, `openapi_url=None`) [openvlharness/services/image_host.py:32-32](). File requests are strictly validated against a 64-character lowercase hex content hash regex (`_NAME`) [openvlharness/services/image_host.py:21-21](). It explicitly checks for symbolic links (`os.path.islink`) and verifies that the real path of the requested file remains anchored inside the root upload directory, preventing path traversal attacks and arbitrary file exposure [openvlharness/services/image_host.py:45-50]().
* **Endpoints**: Exposes a readiness probe at `/health` returning `{"status": "ok"}` [openvlharness/services/image_host.py:34-37]() and a file serving route at `/{name}` using `FileResponse` with the `X-Content-Type-Options: nosniff` header [openvlharness/services/image_host.py:39-51]().

```mermaid
graph TD
    A["Client GET Request"] --> B{"/{name} Route"}
    B --> C{"Matches _NAME Regex?"}
    C -->|No| D["Raise HTTP 404"]
    C -->|Yes| E{"Is Symlink or Non-file?"}
    E -->|Yes| D
    E -->|No| F{"Path Escapes Root Directory?"}
    F -->|Yes| D
    F -->|No| G["Serve FileResponse"]
```
*Sources: [openvlharness/services/image_host.py:24-53](), [tests/test_image_upload_local.py:71-119]()*

---

## 4. Reachability Verification and Degradation Monitoring

Serper Lens returns an HTTP 200 with an empty result set both when an image has no visual matches *and* when it fails to fetch the query image URL [openvlharness/services/tools/image_upload_utils.py:156-159](). To disambiguate these cases, OpenVLHarness performs proactive reachability checks [openvlharness/services/tools/image_upload_utils.py:156-159]().

### Verification Workflow
* **Base URL Validation**: The function `public_url_problem` attempts to fetch the published URL from the local process [openvlharness/services/tools/image_upload_utils.py:183-185](). Base URLs pointing to private, loopback, or unspecifed hosts (`_is_private_host`) are rejected at upload time unless explicitly overridden during testing [openvlharness/services/tools/image_upload_utils.py:166-175](), [tests/test_image_host_reachability.py:105-114]().
* **Verification Caching**: Each unique base URL is verified once per process prior to the first search (`_verified_base_urls`) [openvlharness/services/tools/image_upload_utils.py:156-163]().
* **Error Handling & Telemetry**: If a published image cannot be fetched (e.g., due to an expired tunnel or dead server), `ImageHostUnreachableError` is raised [openvlharness/services/tools/image_upload_utils.py:152-154](), [tests/test_image_host_reachability.py:94-100](). This failure increments the degradation counter under `image_host:unreachable` in the runtime telemetry snapshot and forces re-verification on subsequent uploads [openvlharness/services/tools/image_upload_utils.py:156-160](), [tests/test_image_host_reachability.py:94-104]().

```mermaid
graph TD
    A["Image_Search_Tool.execute"] --> B["upload_image_bytes"]
    B --> C["public_url_problem"]
    C --> D{"Base URL in _verified_base_urls?"}
    D -->|Yes| E["Skip Verification"]
    D -->|No| F["HTTP GET Public URL"]
    F --> G{"Fetch Successful & Matches Hash?"}
    G -->|Yes| H["Add Base URL to _verified_base_urls"]
    G -->|No| I["Raise ImageHostUnreachableError"]
    I --> J["Increment degradation Counter image_host:unreachable"]
    J --> K["Report QUERY IMAGE NOT REACHABLE to Agent"]
```
*Sources: [openvlharness/services/tools/image_upload_utils.py:152-185](), [tests/test_image_host_reachability.py:84-162]()*

Sources: [openvlharness/services/tools/image_upload_utils.py:152-185](), [openvlharness/services/image_host.py:1-69](), [openvlharness/services/tools/serper_text_search/README.md:26-60](), [tests/test_image_upload_local.py:1-122](), [tests/test_image_host_reachability.py:1-162]()

---

# Page: Python Coding Agent and Local Executor

# Python Coding Agent and Local Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openvlharness/bootstrap.py](openvlharness/bootstrap.py)
- [openvlharness/services/degradation.py](openvlharness/services/degradation.py)
- [openvlharness/services/server.py](openvlharness/services/server.py)
- [openvlharness/services/tools/python_coding_agent/README.md](openvlharness/services/tools/python_coding_agent/README.md)
- [openvlharness/services/tools/python_coding_agent/catalog.py](openvlharness/services/tools/python_coding_agent/catalog.py)
- [openvlharness/services/tools/python_coding_agent/tool.py](openvlharness/services/tools/python_coding_agent/tool.py)
- [openvlharness/services/tools/python_executor_local/README.md](openvlharness/services/tools/python_executor_local/README.md)
- [openvlharness/services/tools/python_executor_local/executor.py](openvlharness/services/tools/python_executor_local/executor.py)
- [tests/test_python_executor.py](tests/test_python_executor.py)
- [tests/test_security_boundaries.py](tests/test_security_boundaries.py)

</details>



## Purpose and Scope
This section details the implementation of the Python Coding Agent (`Python_Coding_Agent_Tool`) and the Local Subprocess Executor (`python_executor_local`). The coding agent is a specialized sub-agent that translates natural language objectives into executable Python code over pre-loaded tool-result bindings. The local executor safely runs this generated code inside an isolated subprocess with strict resource bounds, timeout deadlines, and environment sanitization.

Sources: [openvlharness/services/tools/python_coding_agent/tool.py:1-5], [openvlharness/services/tools/python_executor_local/executor.py:1-7]()

---

## 1. Code-Generating Sub-Agent Architecture
The `Python_Coding_Agent_Tool` class manages the generation phase. It takes a high-level natural language `objective` and structured binding metadata, builds a structured prompt incorporating a rich data catalog, and interacts with a model adapter to extract a valid Python code block.

```mermaid
graph TD
    A["MainAgent"] -->|"Calls Python_Coding_Agent_Tool"| B["Python_Coding_Agent_Tool.execute"]
    B -->|"Retrieves binding_descriptors"| C["build_rich_data_catalog"]
    C -->|"Returns catalog text"| D["Python_Coding_Agent_Tool._build_prompt"]
    D -->|"Constructs messages with SYSTEM_PROMPT"| E["ModelAdapter.generate_text"]
    E -->|"Returns LLM text content"| F["extract_python_code"]
    F -->|"Returns generated_code"| B
```
Sources: [openvlharness/services/tools/python_coding_agent/tool.py:55-159](), [openvlharness/services/tools/python_coding_agent/catalog.py:3-55]()

The tool exposes an `INPUT_SCHEMA` requiring an `objective` string and forbidding extra properties [openvlharness/services/tools/python_coding_agent/tool.py:14-31](). The system prompt instructs the LLM to write code utilizing pre-loaded variables without reassigning them, restricts allowed imports, and enforces strict output formats using markdown code fences [openvlharness/services/tools/python_coding_agent/tool.py:33-52]().

Sources: [openvlharness/services/tools/python_coding_agent/tool.py:14-52]()

---

## 2. Data Catalog of Bindings
To allow the coding model to correctly reference variables already present in the execution scope, `build_rich_data_catalog` formats memory descriptors into a Python-comment-style reference guide [openvlharness/services/tools/python_coding_agent/catalog.py:3-55]().

The catalog maps variable keys to their provenance (e.g., source tools and arguments) and details structural field types, shapes, and previews [openvlharness/services/tools/python_coding_agent/catalog.py:19-55]().

Sources: [openvlharness/services/tools/python_coding_agent/catalog.py:3-55]()

---

## 3. Sandboxed Subprocess Executor and Deadlines
Once code is generated, the local executor runs it within the agent host. Unlike remote HTTP backends, the local executor operates directly on copied in-memory bindings (such as NumPy arrays) to preserve exact types and dimensions [openvlharness/services/tools/python_executor_local/README.md:1-8]().

```mermaid
graph TD
    A["PreparedExecutionContext"] -->|"Validates names/types"| B["validate_context_bindings"]
    B -->|"Passes bindings dictionary"| C["execute_python_code"]
    C -->|"Sanitizes & creates subprocess"| D["subprocess.Popen"]
    D -->|"Monitors deadline & captures pipes"| E["CodeExecutionTimeoutError / Results"]
    E -->|"Extracts variable previews"| F["_render_namespace_variables"]
```
Sources: [openvlharness/services/tools/python_executor_local/executor.py:44-162](), [tests/test_python_executor.py:18-85]()

### Context Validation and Security Boundaries
Context bindings are validated via `validate_context_bindings()`, which checks that variable names are valid Python identifiers, non-keywords, and non-reserved (`__builtins__`) [openvlharness/services/tools/python_executor_local/executor.py:93-155](). Values are verified for JSON-compatibility or NumPy array compatibility, rejecting non-finite floats [openvlharness/services/tools/python_executor_local/executor.py:100-122]().

The executor runs code as the current user inside a temporary working directory with network and filesystem access, but strips sensitive environment variables matching `KEY`, `TOKEN`, `SECRET`, `PASSWORD`, `CREDENTIAL`, or starting with `AWS_` or `GOOGLE_APPLICATION` [openvlharness/services/tools/python_coding_agent/README.md:26-32](), [openvlharness/services/tools/python_executor_local/executor.py:36-37]().

Sources: [openvlharness/services/tools/python_coding_agent/README.md:26-32](), [openvlharness/services/tools/python_executor_local/executor.py:36-155]()

### Output Bounding and Timeouts
Execution is bounded by explicit limits to prevent runaway tasks:
* **Output bytes**: Capped at `MAX_OUTPUT_BYTES` (64 KiB), with truncation markers [openvlharness/services/tools/python_coding_agent/README.md:13-14](), [openvlharness/services/tools/python_executor_local/executor.py:31]().
* **Variables**: At most `MAX_VARIABLES` (64) variables are returned in previews, limited by `MAX_VARIABLE_PREVIEW` (2,048 characters) and `MAX_VARIABLE_TOTAL` (16,384 characters) [openvlharness/services/tools/python_coding_agent/README.md:14-16](), [openvlharness/services/tools/python_executor_local/executor.py:32-34]().
* **Deadlines**: A positive finite deadline triggers `CodeExecutionTimeoutError`, terminating the subprocess and its process group on POSIX systems [openvlharness/services/tools/python_coding_agent/README.md:20-24](), [openvlharness/services/tools/python_executor_local/executor.py:39-41]().

Sources: [openvlharness/services/tools/python_coding_agent/README.md:13-24](), [openvlharness/services/tools/python_executor_local/executor.py:31-41]()

---

## 4. Tool Router Integration
In `openvlharness/services/server.py`, the `python_coding_agent` backend is mapped under `BACKEND_GROUPS` to the `coding` category with a default concurrency limit of 10 [openvlharness/services/server.py:26-29](). 

During app construction, the router configures the Python coding tool with either inherited orchestrator options or a dedicated 600-second HTTP timeout [openvlharness/services/server.py:112-119]().

Sources: [openvlharness/services/server.py:22-29], [openvlharness/services/server.py:112-119]()

---

# Page: Reliability: Retries, Degradation, and Security Boundaries

# Reliability: Retries, Degradation, and Security Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [openvlharness/bootstrap.py](openvlharness/bootstrap.py)
- [openvlharness/services/degradation.py](openvlharness/services/degradation.py)
- [openvlharness/services/server.py](openvlharness/services/server.py)
- [openvlharness/services/tools/http_utils.py](openvlharness/services/tools/http_utils.py)
- [openvlharness/services/tools/python_coding_agent/tool.py](openvlharness/services/tools/python_coding_agent/tool.py)
- [openvlharness/services/tools/serper_common.py](openvlharness/services/tools/serper_common.py)
- [tests/test_security_boundaries.py](tests/test_security_boundaries.py)
- [tests/test_serper_image_search_empty_retry.py](tests/test_serper_image_search_empty_retry.py)
- [tests/test_serper_request_error_body.py](tests/test_serper_request_error_body.py)

</details>



## Purpose and Scope
This document details the reliability patterns, telemetry mechanisms, and security boundaries implemented in OpenVLHarness. It covers exponential backoff logic for external API interactions, process-wide degradation counters tracking silent fallbacks, the `/backend-status` telemetry interface, and argument whitelisting within the FastAPI tool router (`openvlharness/services/server.py`) to prevent untrusted agent overrides of runtime and infrastructure fields.

Sources: `openvlharness/services/server.py:1-155` [openvlharness/services/server.py:1-155](), `openvlharness/services/degradation.py:1-50` [openvlharness/services/degradation.py:1-49]()

---

## 1. Exponential Backoff and Network Resiliency
External tools communicating with third-party providers (such as Serper search or custom HTTP services) employ structured retry logic with exponential backoff to handle transient network faults and rate limits.

In `openvlharness/services/tools/serper_common.py`, transient HTTP error codes are explicitly defined (`_TRANSIENT_HTTP_CODES`), covering server errors (`500`, `502`, `503`, `504`) and rate limiting (`429`) [openvlharness/services/tools/serper_common.py:83-89](). Permanent errors (such as client errors outside this set) fail fast without retrying.

Additionally, reverse image search (Google Lens via Serper) can return empty organic results (`organic: []`) on initial calls while matching successfully on subsequent attempts. To mitigate this, `Image_Search_Tool` implements an empty-result retry loop governed by `LENS_EMPTY_MAX_ATTEMPTS` and backoff parameters [tests/test_serper_image_search_empty_retry.py:1-133]().

```mermaid
graph TD
    A["ClientRequest"] --> B["SerperClientCall"]
    B --> C{{"HTTPStatusCheck"}}
    C -->| "Transient 5xx/429" | D["ExponentialBackoffDelay"]
    D --> B
    C -->| "Permanent 4xx" | E["SerperRequestError"]
    C -->| "Success 200" | F["ParseResults"]
    F --> G{{"ResultsEmpty"}}
    G -->| "Yes & Attempts < Max" | H["LensEmptyBackoff"]
    H --> B
    G -->| "No or Max Reached" | I["ReturnToolOutput"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Serper and Lens Retry Flow bridging network status handling to client execution.*

Sources: `openvlharness/services/tools/serper_common.py:83-158` [openvlharness/services/tools/serper_common.py:83-158](), `tests/test_serper_image_search_empty_retry.py:1-134` [tests/test_serper_image_search_empty_retry.py:1-133]()

---

## 2. Silent Degradation Telemetry and Backend Status
A silent degradation occurs when a tool encounters an upstream failure (such as a summarizer timeout or a missing auxiliary model) but falls back to a weaker output format (such as returning raw search text instead of an aggregated summary). These events do not produce HTTP error codes or crash the tool execution loop.

To surface these failures, `openvlharness/services/degradation.py` provides process-wide, thread-safe monotonic counters [openvlharness/services/degradation.py:1-49](). 

### Key Functions in Degradation Tracking
* `record(kind, *, tool, reason)`: Increments coarse-grained bucket counts (`_COUNTS[kind]`) and specific reason counts (`_COUNTS[kind:reason]`), storing metadata and timestamps in `_LAST` [openvlharness/services/degradation.py:24-37]().
* `snapshot()`: Returns a JSON-serializable dictionary of all counts and last-seen degradation events [openvlharness/services/degradation.py:39-43]().
* `reset()`: Clears all counters, used primarily in test suites [openvlharness/services/degradation.py:45-49]().

The FastAPI router exposes these metrics directly via the `/backend-status` endpoint in `openvlharness/services/server.py`.

```mermaid
graph TD
    A["ToolExecution"] --> B{{"UpstreamFailureOrFallback"}}
    B -->| "Fallback Triggered" | C["degradation.record(kind, tool, reason)"]
    C --> D["ProcessWideCountersStore"]
    E["OperatorOrHealthCheck"] --> F["GET /backend-status"]
    F --> G["degradation.snapshot()"]
    G --> H["JSONResponseWithCounts"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Degradation telemetry data flow bridging runtime fallback events to the `/backend-status` route.*

Sources: `openvlharness/services/degradation.py:1-50` [openvlharness/services/degradation.py:1-49](), `openvlharness/services/server.py:141-155` [openvlharness/services/server.py:141-155]()

---

## 3. Security Boundaries and Argument Whitelisting
To prevent prompt-injected or untrusted agent calls from overriding internal infrastructure fields, file paths, or router settings, the tool router enforces strict validation on incoming execution payloads [tests/test_security_boundaries.py:1-65]().

### Request Validation Model
The FastAPI app defines `ExecuteRequest` using Pydantic with `ConfigDict(extra="forbid")`:

```python
class ExecuteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool_name: str
    tool_call_id: str
    args: dict = Field(default_factory=dict)
```
*Citation: `openvlharness/services/server.py:32-41` [openvlharness/services/server.py:32-41]()*

Furthermore, capability executors explicitly reject runtime and infrastructure arguments like `image_path` or `image_paths` passed through tool arguments when local server boundaries prohibit direct host file access, forcing clients to transmit base64-encoded payload data (`image_base64`) instead [tests/test_security_boundaries.py:18-39]().

```mermaid
graph TD
    A["IncomingAgentJSONRequest"] --> B["ExecuteRequestValidation"]
    B --> C{{"ExtraFieldsPresent"}}
    C -->| "Yes" | D["PydanticValidationError422"]
    C -->| "No" | E["ToolExecuteRouter"]
    E --> F{{"ContainsRestrictedArgs(image_path)"}}
    F -->| "Yes" | G["ToolArgumentError400"]
    F -->| "No" | H["SuccessfulToolExecution"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 3: Security boundary and argument whitelisting enforcement flow.*

Sources: `openvlharness/services/server.py:32-41` [openvlharness/services/server.py:32-41](), `tests/test_security_boundaries.py:1-66` [tests/test_security_boundaries.py:1-65]()

---

# Page: Evaluation Kit

# Evaluation Kit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/cli.py](evaluation_kit/cli.py)
- [evaluation_kit/dataset/__init__.py](evaluation_kit/dataset/__init__.py)
- [evaluation_kit/dataset/hf_release.py](evaluation_kit/dataset/hf_release.py)
- [evaluation_kit/dataset/image_base.py](evaluation_kit/dataset/image_base.py)
- [evaluation_kit/runner.py](evaluation_kit/runner.py)
- [run_benchmark.py](run_benchmark.py)
- [tests/evaluation/test_cli_end_to_end.py](tests/evaluation/test_cli_end_to_end.py)
- [tests/evaluation/test_eval_only.py](tests/evaluation/test_eval_only.py)
- [tests/evaluation/test_search_subsets.py](tests/evaluation/test_search_subsets.py)

</details>



The OpenVLHarness Evaluation Kit provides a benchmark execution and scoring harness designed for evaluating Multimodal Large Language Models (MLLMs) equipped with tool-use capabilities and multimodal memory. The evaluation kit coordinates command-line execution, dataset loading from Hugging Face releases, iterative agent inference via `runner.py`, rigorous LLM-based and programmatic judging, and structured reporting.

For detailed technical implementations, see the child pages:
- [CLI, Runner, and Run Artifacts](#4.1)
- [Datasets](#4.2)
- [Judges and Scoring](#4.3)
- [Shared Helpers (smp/, utils/, eval_injection)](#4.4)

```mermaid
graph TD
    CLI["openvlharness-eval CLI (cli.py)"] --> Runner["Inference Runner (runner.py)"]
    Runner --> Dataset["Dataset Loaders (dataset/)"]
    Runner --> Judge["Judges & Scorers (utils/)"]
    Dataset --> HF["Hugging Face Releases (hf_release.py)"]
    
    subgraph "Code Entity Space"
    CLI
    Runner
    Dataset
    Judge
    HF
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `evaluation_kit/cli.py:1-42`, `evaluation_kit/runner.py:1-30`, `evaluation_kit/dataset/__init__.py:1-55`

---

## 4.1 CLI, Runner, and Run Artifacts

The command-line interface entry point `openvlharness-eval` (or `run_benchmark.py` at the repository root) parses configuration options, sets up logging, validates manifest compatibility, and orchestrates either full inference runs or evaluation-only passes over saved predictions. The runner manages task queues, atomic result commitments using `file_db`, and output generation including prediction tables, trace json files, and HTML reports.

For a comprehensive breakdown of entrypoint modes, manifest versioning, redaction rules, and database atomicity, see [CLI, Runner, and Run Artifacts](#4.1).

Sources: `run_benchmark.py:1-6`, `evaluation_kit/cli.py:1-42`, `evaluation_kit/runner.py:90-124`

---

## 4.2 Datasets

The evaluation suite integrates numerous benchmark families adapted from VLMEvalKit and custom OpenVLHarness releases. Datasets inherit from `ImageBaseDataset` and automatically download TSVs and image zip archives from Hugging Face via `hf_release.py`. The framework supports short-answer tasks, multiple-choice questions (MCQ), yes/no questions (YORN), complex counting benchmarks, spatial reasoning, and advanced web search or browsing challenges.

For full details on dataset loaders, HF dataset MD5 registries, encrypted splits, and preparation scripts, see [Datasets](#4.2).

Sources: `evaluation_kit/dataset/image_base.py:1-76`, `evaluation_kit/dataset/hf_release.py:1-67`, `evaluation_kit/dataset/__init__.py:1-55`

---

## 4.3 Judges and Scoring

Scoring predictions relies on a hybrid architecture of programmatic matching utilities (exact match, regex extraction) and LLM-based evaluation protocols (such as HLE, Judge_RS, and Judge_VDR). The judge subsystem handles API client requests, response caching, pre-flight credential checks, and fallback logic when API keys are restricted or redacted.

For deeper coverage of judge protocols, API client management, and scoring modes, see [Judges and Scoring](#4.3).

Sources: `evaluation_kit/cli.py:150-178`, `tests/evaluation/test_eval_only.py:79-113`

---

## 4.4 Shared Helpers (smp/, utils/, eval_injection)

The evaluation layer leverages a suite of shared helper modules adapted from VLMEvalKit (`smp/`), general reporting utilities (`utils/reporting_utils.py`), execution state trackers, and agent evaluation injectors (`eval_injection.py`). These components handle file I/O, base64/image transformations, JSON serialization (`NumpyEncoder`), progress tracking, and trajectory-to-message reconstruction.

For specific implementation details regarding shared utilities, loggers, and tool injection mechanisms, see [Shared Helpers (smp/, utils/, eval_injection)](#4.4).

Sources: `evaluation_kit/runner.py:1-22`, `evaluation_kit/utils/eval_injection.py:1-33`

---

## Evaluation Kit Execution Flow

The following diagram bridges the natural language conceptual view of the evaluation pipeline to the concrete code entities invoked during benchmark execution.

```mermaid
graph TD
    EvalCLI["main() in evaluation_kit/cli.py"] --> LoadConfig["load_agent_config() / load_judge_config()"]
    LoadConfig --> BuildDataset["build_dataset() in evaluation_kit/dataset/__init__.py"]
    BuildDataset --> EnsureHF["ensure_hf_images() in evaluation_kit/dataset/hf_release.py"]
    LoadConfig --> RunInference["_make_committed_gen() in evaluation_kit/runner.py"]
    RunInference --> FileDB["claim_and_heartbeat() in evaluation_kit/utils/file_db.py"]
    RunInference --> Trajectory["build_trajectory_records() in evaluation_kit/utils/reporting_utils.py"]
    
    subgraph "Code Entity Space"
    EvalCLI
    LoadConfig
    BuildDataset
    EnsureHF
    RunInference
    FileDB
    Trajectory
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `evaluation_kit/cli.py:1-42`, `evaluation_kit/dataset/__init__.py:80-104`, `evaluation_kit/dataset/hf_release.py:117-132`, `evaluation_kit/runner.py:90-148`

---

# Page: CLI, Runner, and Run Artifacts

# CLI, Runner, and Run Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/cli.py](evaluation_kit/cli.py)
- [evaluation_kit/runner.py](evaluation_kit/runner.py)
- [evaluation_kit/utils/file_db.py](evaluation_kit/utils/file_db.py)
- [evaluation_kit/utils/mp_util.py](evaluation_kit/utils/mp_util.py)
- [evaluation_kit/utils/reporting_utils.py](evaluation_kit/utils/reporting_utils.py)
- [run_benchmark.py](run_benchmark.py)
- [tests/evaluation/test_cli_end_to_end.py](tests/evaluation/test_cli_end_to_end.py)
- [tests/evaluation/test_eval_only.py](tests/evaluation/test_eval_only.py)
- [tests/evaluation/test_file_db.py](tests/evaluation/test_file_db.py)
- [tests/evaluation/test_per_example_real_reporting.py](tests/evaluation/test_per_example_real_reporting.py)
- [tests/evaluation/test_raw_trace_reporting.py](tests/evaluation/test_raw_trace_reporting.py)
- [tests/evaluation/test_run_identity.py](tests/evaluation/test_run_identity.py)
- [tests/test_raw_trace.py](tests/test_raw_trace.py)

</details>



The evaluation layer of OpenVLHarness provides a standardized benchmark harness centered around the `openvlharness-eval` entrypoint [evaluation_kit/cli.py:1-6]. This module orchestrates end-to-end model inference, atomic sample persistence, dataset evaluation, and result aggregation across 22 supported multimodal benchmarks.

---

## 1. CLI Entrypoint and Execution Modes

The command-line interface is initialized via `run_benchmark.py` [run_benchmark.py:1-6], which delegates execution to `evaluation_kit.cli.main()` [evaluation_kit/cli.py:1-43]. It parses operational flags (`--mode`, `--data`, `--run-dir`, `--config`, `--judge-config`) and configures runtime environments via `.env` loading [evaluation_kit/cli.py:17-18].

### Execution Modes
*   `infer`: Runs model inference over the requested datasets using the agent specified in the configuration, but skips final evaluation.
*   `eval`: Evaluation-only mode [tests/evaluation/test_eval_only.py:1-2]. It reads saved prediction outputs (`.xlsx`, `.tsv`, `.json`) from a previous run directory without initializing inference dependencies, model adapters, or tool routers [tests/evaluation/test_eval_only.py:40-52].
*   `all` (default): Performs inference on incomplete datasets followed immediately by evaluation and reporting.

Resumable runs are discovered by searching backwards through run directories (`_find_resumable_run_dir`) to match agent and judge version hashes before picking up unfinished tasks [evaluation_kit/cli.py:65-147].

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Entrypoint"]
        Inference["Inference Mode"]
        EvalOnly["Evaluation-Only Mode"]
    end

    subgraph "Code Entity Space"
        Main["run_benchmark.py:main"] --> CLIMod["evaluation_kit/cli.py:main"]
        CLIMod --> ModeCheck{"mode parameter"}
        ModeCheck -->|infer / all| Runner["evaluation_kit/runner.py:infer_image_job"]
        ModeCheck -->|eval| SavedPreds["evaluation_kit/cli.py:_saved_prediction_files"]
        Runner --> FileDB["evaluation_kit/utils/file_db.py"]
        SavedPreds --> DatasetEval["evaluation_kit/dataset/"]
    end

    CLI -.-> Main
    Inference -.-> Runner
    EvalOnly -.-> SavedPreds

    style CLI fill:#none,stroke:#333,stroke-width:2px
    style Main fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [run_benchmark.py:1-5](), [evaluation_kit/cli.py:1-43](), [evaluation_kit/cli.py:65-147](), [evaluation_kit/runner.py:1-22](), [tests/evaluation/test_eval_only.py:1-52]()*

---

## 2. Run Manifests, Identity, and Redaction

Every evaluation execution generates a strict run identity managed by `evaluation_kit.utils.run_identity` (imported in `evaluation_kit/cli.py` [evaluation_kit/cli.py:34-41]). 

### Manifest Components
*   **Run ID**: Formatted as `agent_{ver}_judge_{ver}_{YYYYMMDD}_{HHMMSS}_{tag}` [tests/evaluation/test_run_identity.py:132-137].
*   **Configuration Snapshots**: Redacts sensitive environment keys and credentials via `redact_sensitive_fields` [tests/evaluation/test_run_identity.py:84-91] so artifacts can be shared safely.
*   **Resolved Model Profiles**: Captures the exact prompt bundles, tokenizers, and model parameters in use at runtime [tests/evaluation/test_run_identity.py:70-94].
*   **Compatibility Validation**: `validate_manifest_compatibility` ensures that resuming a run or performing subsequent evaluations does not silently alter prompt templates, system instructions, or model capability contracts [tests/evaluation/test_run_identity.py:70-108].

```mermaid
graph TD
    subgraph "Config Space"
        AgentYAML["Agent Configuration YAML"]
        JudgeYAML["Judge Configuration YAML"]
    end

    subgraph "Identity & Validation Space"
        BuildManifest["evaluation_kit/utils/run_identity.py:build_run_manifest"]
        Redact["evaluation_kit/utils/run_identity.py:redact_sensitive_fields"]
        Validate["evaluation_kit/utils/run_identity.py:validate_manifest_compatibility"]
        ManifestJSON["run_manifest.json"]
    end

    AgentYAML --> BuildManifest
    JudgeYAML --> BuildManifest
    BuildManifest --> Redact
    Redact --> ManifestJSON
    ManifestJSON --> Validate

    style BuildManifest fill:#none,stroke:#333,stroke-width:2px
    style Validate fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [evaluation_kit/cli.py:34-41](), [tests/evaluation/test_run_identity.py:1-131]*

---

## 3. Inference Runner and Per-Example Sidecars

The inference loop in `evaluation_kit/runner.py` [evaluation_kit/runner.py:1-165] executes model generation per benchmark row and wraps outputs in comprehensive debugging sidecars. 

### Sidecar Generation Workflow
Through `_make_committed_gen` [evaluation_kit/runner.py:90-114], each successful completion commits atomic updates:
1.  **Canonical Record**: `results/<shard>/<idx>/record.json` storing the exact model output and completion status [evaluation_kit/runner.py:106].
2.  **Full Trajectory Payload**: `full_trajectories/<idx>.json` recording complete message exchanges, reasoning steps, token usage, and image references (gated by `FULL_TRAJECTORIES_LIMIT`) [evaluation_kit/runner.py:50-87, 107].
3.  **Tool Detections**: `tool_detections/<idx>.json` populated only when spatial grounding or perception tools emit bounding boxes [evaluation_kit/runner.py:112, 164-165].
4.  **HTML Reports**: `htmls/<idx>.html` rendering conversation steps for inspection (gated by `html_limit`) [evaluation_kit/runner.py:111].
5.  **Raw Traces**: `raw_traces/<idx>.json` containing exact provider payloads, token IDs, and raw base64 images when raw trace export is requested [evaluation_kit/runner.py:113].

```mermaid
graph TD
    subgraph "Natural Language Space"
        ModelGen["Model Generation Task"]
        Sidecars["Run Sidecars & Artifacts"]
    end

    subgraph "Code Entity Space"
        InferJob["evaluation_kit/runner.py:infer_image_job"] --> CommitGen["evaluation_kit/runner.py:_make_committed_gen"]
        CommitGen --> BuildPayload["evaluation_kit/runner.py:_build_full_trajectory_payload"]
        BuildPayload --> RecordJSON["results/<shard>/<idx>/record.json"]
        BuildPayload --> TrajectoryJSON["full_trajectories/<idx>.json"]
        CommitGen --> ToolDet["tool_detections/<idx>.json"]
        CommitGen --> HTMLReport["htmls/<idx>.html"]
        CommitGen --> RawTrace["raw_traces/<idx>.json"]
    end

    ModelGen -.-> InferJob
    Sidecars -.-> RecordJSON

    style InferJob fill:#none,stroke:#333,stroke-width:2px
    style CommitGen fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [evaluation_kit/runner.py:1-165]*

---

## 4. Atomic Persistence via `file_db`

To avoid quadratic slowdowns from cumulative pickle rewrites during heavy tool-use benchmarks, `evaluation_kit.utils.file_db` implements concurrent, atomic per-example persistence [evaluation_kit/utils/file_db.py:1-16].

### Directory Layout
```text
<work_dir>/
├── results/<shard>/<idx>/record.json   # Canonical source of truth per sample
├── _claims/<idx>.lock                  # O_EXCL exclusive lock file
└── _done/<idx>.flag                    # Empty sentinel indicating completion
```

### Key Functions and Synchronization Mechanisms
*   `file_db.claim(work_dir, idx)`: Uses `O_CREAT | O_EXCL` file creation flags to claim sample execution rights across multi-process workers [evaluation_kit/utils/file_db.py:99-132].
*   **Stale Claim Reclamation**: Dead or abandoned worker claims are automatically detected via process liveness checks (`os.kill(pid, 0)`) or stale modification timestamps (`DEFAULT_STALE_SECONDS`), reclaimed safely under a sibling `.reclaiming` mutex [evaluation_kit/utils/file_db.py:70-174].
*   `file_db.Heartbeat`: A background daemon thread that periodically touches active claim lock mtimes to prevent long-running capability calls from being falsely evicted as stale [evaluation_kit/utils/file_db.py:184-210].
*   `file_db.commit_atomic(work_dir, idx, record)`: Writes records to a temporary file within the shard directory and atomically renames it into place alongside the creation of the `_done/<idx>.flag` file [evaluation_kit/utils/file_db.py:211-250].

| Function / Class | File Path | Role |
| :--- | :--- | :--- |
| `claim` | `evaluation_kit/utils/file_db.py` | Atomically acquires exclusive execution lock on task index `idx`. |
| `Heartbeat` | `evaluation_kit/utils/file_db.py` | Refreshes lock modification time during long model or tool operations. |
| `commit_atomic` | `evaluation_kit/utils/file_db.py` | Writes result records and creates completion sentinel flags atomically. |
| `load_done_set` | `evaluation_kit/utils/file_db.py` | Discovers finished samples via fast directory listings instead of parsing large dumps. |

*Sources: [evaluation_kit/utils/file_db.py:1-250](), [tests/evaluation/test_file_db.py:1-187]*

---

# Page: Datasets

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/__init__.py](evaluation_kit/dataset/__init__.py)
- [evaluation_kit/dataset/embspatialbench.py](evaluation_kit/dataset/embspatialbench.py)
- [evaluation_kit/dataset/erqabench.py](evaluation_kit/dataset/erqabench.py)
- [evaluation_kit/dataset/hf_release.py](evaluation_kit/dataset/hf_release.py)
- [evaluation_kit/dataset/image_base.py](evaluation_kit/dataset/image_base.py)
- [evaluation_kit/dataset/mindcubebench.py](evaluation_kit/dataset/mindcubebench.py)
- [evaluation_kit/dataset/sparbench.py](evaluation_kit/dataset/sparbench.py)
- [tests/evaluation/test_search_subsets.py](tests/evaluation/test_search_subsets.py)

</details>



## Purpose and Scope

The `OpenVLHarness` evaluation kit provides a unified benchmarking infrastructure adapted and extended from VLMEvalKit [evaluation_kit/dataset/image_base.py:1-1](). It manages multimodal datasets, handles automated TSV and image downloading from HuggingFace [evaluation_kit/dataset/hf_release.py:1-17](), maps dataset names to specific dataset classes [evaluation_kit/dataset/__init__.py:41-49](), and supports advanced evaluation protocols for spatial understanding, counting, web search, short-answer VQA, and browsing.

As a parent page, this section provides a high-level overview of the dataset architecture, HuggingFace dataset releases, and benchmark families. For detailed coverage, refer to the child pages:
- [Short-Answer and VQA Datasets](#4.2.1)
- [Search and Browsing Benchmarks](#4.2.2)
- [Dataset Preparation Scripts](#4.2.3)

Sources: `evaluation_kit/dataset/image_base.py:1-5`, `evaluation_kit/dataset/hf_release.py:1-17`, `evaluation_kit/dataset/__init__.py:41-49`

---

## 4.2.1 Dataset Base Classes and Registry Architecture

All image-based benchmarks inherit from `ImageBaseDataset`, which defines common loading routines, image root resolution via `img_root_map`, base64 decoding, and TSV initialization [evaluation_kit/dataset/image_base.py:8-111](). 

The dataset registry in `evaluation_kit/dataset/__init__.py` collects all supported dataset classes into `IMAGE_DATASET` and builds a flat list `SUPPORTED_DATASETS` [evaluation_kit/dataset/__init__.py:41-55](). The helper function `build_dataset` maps a dataset string name to its respective class instance or falls back to custom local TSVs [evaluation_kit/dataset/__init__.py:80-104]().

Title: Dataset Architecture Mapping
```mermaid
graph TD
    A["DatasetName_NaturalLanguage"] --> B["build_dataset"]
    B --> C["IMAGE_DATASET"]
    C --> D["ImageBaseDataset"]
    
    sub:ImageBaseDataset["ImageBaseDataset class"]
    sub:ImageBaseDataset --> E["img_root_map"]
    sub:ImageBaseDataset --> F["prepare_tsv"]
    sub:ImageBaseDataset --> G["dump_image"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `evaluation_kit/dataset/image_base.py:8-111`, `evaluation_kit/dataset/__init__.py:41-55`, `evaluation_kit/dataset/__init__.py:80-104`

---

## 4.2.2 HuggingFace Releases and Storage Resolution

The benchmark harness relies on hosted TSV files and image archives stored in the HuggingFace repository `uclanlp/OpenVLHarness-Evaluation-Datasets` [evaluation_kit/dataset/hf_release.py:29-29](). 

The `hf_release.py` module defines mapping dictionaries (`HF_SPLITS` and `HF_DATASET_MD5`) that track dataset split names, target folders, and expected MD5 checksums [evaluation_kit/dataset/hf_release.py:32-98](). Missing images or encrypted splits are automatically fetched using `ensure_hf_images` and decrypted via `decrypt_hf_split` [evaluation_kit/dataset/hf_release.py:117-165]().

Title: HuggingFace Storage Resolution
```mermaid
graph TD
    A["ImageBaseDataset"] -->|check_missing| B["ensure_hf_images"]
    B -->|download_zip| C["HF_REPO_ID"]
    C --> D["_download_and_unpack"]
    D --> E["$LMUData/images/"]
    
    sub:Encrypted["Encrypted Splits"] --> F["decrypt_hf_split"]
    F --> G["HF_ENCRYPTED"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `evaluation_kit/dataset/hf_release.py:29-165`, `evaluation_kit/dataset/image_base.py:104-105`

---

## 4.2.3 Benchmark Families and Child Pages

The evaluation harness spans multiple distinct benchmark families, ranging from standard multiple-choice and short-answer visual question answering to complex web browsing and spatial-temporal reasoning.

- **Short-Answer and VQA Datasets**: Covers benchmarks such as `ImageShortQA`, `SimpleVQA`, counting tasks (`FSC147`, `PixmoCount`, `CountQA`), and spatial scoring. For details, see [Short-Answer and VQA Datasets](#4.2.1).
- **Search and Browsing Benchmarks**: Encompasses web-interactive evaluation suites including `MMSearch`, `MMSearch-Plus`, `BrowseComp-VL`, `MMBrowseComp`, `VisBrowseBench`, `VDRBench`, `RealXBench`, and `FREAK`. For details, see [Search and Browsing Benchmarks](#4.2.2).
- **Dataset Preparation Scripts**: Details the preprocessing scripts under `scripts/` for data formatting, subset generation (e.g., 300-question hosted test splits), and HuggingFace release building. For details, see [Dataset Preparation Scripts](#4.2.3).

Sources: `evaluation_kit/dataset/__init__.py:41-49`, `tests/evaluation/test_search_subsets.py:7-8`

---

# Page: Short-Answer and VQA Datasets

# Short-Answer and VQA Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/countqa.py](evaluation_kit/dataset/countqa.py)
- [evaluation_kit/dataset/image_mcq.py](evaluation_kit/dataset/image_mcq.py)
- [evaluation_kit/dataset/image_shortqa.py](evaluation_kit/dataset/image_shortqa.py)
- [evaluation_kit/dataset/image_vqa.py](evaluation_kit/dataset/image_vqa.py)
- [evaluation_kit/dataset/image_yorn.py](evaluation_kit/dataset/image_yorn.py)
- [evaluation_kit/dataset/pixmo_count.py](evaluation_kit/dataset/pixmo_count.py)
- [evaluation_kit/dataset/simplevqa.py](evaluation_kit/dataset/simplevqa.py)
- [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py](evaluation_kit/dataset/utils/spatial_bench/cal_scores.py)
- [evaluation_kit/dataset/utils/spatial_bench/matching_func.py](evaluation_kit/dataset/utils/spatial_bench/matching_func.py)
- [evaluation_kit/dataset/utils/yorn.py](evaluation_kit/dataset/utils/yorn.py)
- [tests/evaluation/test_judge_precheck.py](tests/evaluation/test_judge_precheck.py)

</details>



## Purpose and Scope
This page details the implementation of short-answer, Visual Question Answering (VQA), Multiple Choice (MCQ), Yes/No (Y/N), counting, and spatial benchmarks within the OpenVLHarness evaluation kit. It covers core dataset classes, ground-truth candidate normalizers, LLM judge integration wrappers, heuristic evaluation methods, counting pipeline dataflows, and specialized spatial scoring algorithms (`cal_scores.py` and `matching_func.py`).

---

## 1. Short-Answer Datasets (`ImageShortQA` and `SimpleVQA`)

Short-answer datasets require open-ended response generation, evaluated either via rigid alternative matching or advanced LLM-as-a-judge protocols. 

The function `_gt_with_alternatives` parses items from TSV files, handling single string answers, JSON-encoded lists, and auxiliary synonym columns such as `alternative_gt_answers` (FVQA format) or `answer_eval` (Infoseek_GDM format) [evaluation_kit/dataset/image_shortqa.py:16-55]().

```python
# Conceptual extraction flow in _gt_with_alternatives
answer = item.get('answer', '')
# Parses JSON lists and merges alternative columns into a unique candidate list
```

LLM judge evaluations for short-answer formats are dispatched through specific auxiliary evaluation hooks:
- `HLE_style_auxeval`: Uses `HLE_JUDGE_PROMPT` and `parse_hle_judgement` to extract binary accuracy and reasoning logs [evaluation_kit/dataset/image_shortqa.py:58-96]().
- `Judge_RS_auxeval`: Invokes `grade_with_judge_rs` with separate system and user prompts [evaluation_kit/dataset/image_shortqa.py:99-121]().
- `Judge_VDR_auxeval`: Invokes `grade_with_judge_vdr` for VDR contains-based evaluation [evaluation_kit/dataset/image_vqa.py:123-143]().

`SimpleVQA` inherits from `ImageBaseDataset` (`TYPE = "VQA"`) and implements custom evaluation logic in `SimpleVQA.get_scores()` [evaluation_kit/dataset/simplevqa.py:99-143](). It uses an OpenAI client to grade model predictions against ground-truth answers using `COMPARE_ANSWER_PROMPT`, classifying responses into `【正确】` (Correct), `【错误】` (Incorrect), or `【未尝试】` (Not Attempted), and dumps results into `gpt_eval.json` [evaluation_kit/dataset/simplevqa.py:19-179]().

Benchmarks flagged with `REQUIRES_LLM_JUDGE = True` enforce pre-inference checks (`_check_judge`), rejecting execution if an LLM judge is omitted [tests/evaluation/test_judge_precheck.py:1-79]().

```mermaid
graph TD
    A["RawItem"] --> B["_gt_with_alternatives"]
    B --> C{"Judge Protocol"}
    C -->|HLE| D["HLE_style_auxeval"]
    C -->|Judge_RS| E["Judge_RS_auxeval"]
    C -->|Judge_VDR| F["Judge_VDR_auxeval"]
    C -->|SimpleVQA| G["SimpleVQA.get_scores"]
    D --> H["VerdictDict"]
    E --> H
    F --> H
    G --> I["gpt_eval.json"]

    sub: "Sources: evaluation_kit/dataset/image_shortqa.py:16-143, evaluation_kit/dataset/simplevqa.py:19-179"
```

Sources: `evaluation_kit/dataset/image_shortqa.py:16-143`, `evaluation_kit/dataset/simplevqa.py:19-179`, `tests/evaluation/test_judge_precheck.py:1-80`

---

## 2. VQA, MCQ, and Y/N Datasets (`image_vqa`, `image_mcq`, `image_yorn`)

### `ImageVQADataset`
`ImageVQADataset` defines data structures for OCRVQA, TextVQA, DocVQA, InfoVQA, ChartQA, and GQA (`TYPE = 'VQA'`) [evaluation_kit/dataset/image_vqa.py:12-46](). 
- `_get_eval_method()` maps dataset names to metric types such as `vqa_score`, `relaxed_accuracy`, `accuracy`, or `anls` [evaluation_kit/dataset/image_vqa.py:58-71]().
- `evaluate_heuristic()` performs parallelized evaluation using `mp.Pool` or falls back to `_extract_with_judge()` if a non-exact LLM judge is configured, utilizing `guard_cache()` for intermediate caching [evaluation_kit/dataset/image_vqa.py:73-156]().

### `ImageMCQDataset`
`ImageMCQDataset` manages multiple-choice datasets (`TYPE = 'MCQ'`) including MMBench variants, SEEDBench series, ScienceQA, MMT-Bench, AesBench, Q-Bench, and AI2D [evaluation_kit/dataset/image_mcq.py:42-101](). Prompts are structured to extract single-letter options.

### `ImageYORNDataset`
`ImageYORNDataset` handles Yes/No benchmarks (`TYPE = 'Y/N'`) like MME, HallusionBench, POPE, AMBER, and VSR-zeroshot [evaluation_kit/dataset/image_yorn.py:10-29](). 
- `evaluate()` extracts structured Yes/No decisions via `YOrN_Extraction`, invoking `YOrN_auxeval` for unknown responses [evaluation_kit/dataset/image_yorn.py:41-92]().
- Dataset-specific aggregators—`MME_rating`, `Hallusion_rating`, `POPE_rating`, `AMBER_rating`, and `VSR_rating`—compute specialized sub-metrics and F1 scores [evaluation_kit/dataset/image_yorn.py:104-115](), [evaluation_kit/dataset/utils/yorn.py:5-192]().

```mermaid
graph TD
    A["ImageBaseDataset"] --> B["ImageVQADataset"]
    A --> C["ImageMCQDataset"]
    A --> D["ImageYORNDataset"]
    B --> E["evaluate_heuristic"]
    C --> F["compute_mcq_score"]
    D --> G["YOrN_Extraction"]
    G --> H["MME_rating / POPE_rating"]

    sub: "Sources: evaluation_kit/dataset/image_vqa.py:12-156, evaluation_kit/dataset/image_mcq.py:42-101, evaluation_kit/dataset/image_yorn.py:10-120"
```

Sources: `evaluation_kit/dataset/image_vqa.py:12-156`, `evaluation_kit/dataset/image_mcq.py:42-101`, `evaluation_kit/dataset/image_yorn.py:10-120`, `evaluation_kit/dataset/utils/yorn.py:5-192`

---

## 3. Counting Benchmarks (`CountQA` and `PixmoCount`)

Counting benchmarks measure precise object enumeration in complex visual scenes.

### `CountQA`
- `build_countqa_tsv()` downloads the HuggingFace dataset (`Jayant-Sravan/CountQA`), flattens per-image multi-question lists into individual TSV rows, saves JPEG images to `$LMUData/images/CountQA/`, and appends ` Your final answer should be a single integer.` to questions [evaluation_kit/dataset/countqa.py:21-54]().
- `CountQA.evaluate()` parses integer predictions using `parse_count` without LLM auxiliary extractors, computing Exact Match (`acc`), Relative Accuracy at 5% (`RA@5`), and 10% (`RA@10`) [evaluation_kit/dataset/countqa.py:78-108](). Per-row metrics are emitted via `emit_counting_per_row` [evaluation_kit/dataset/countqa.py:113-135]().

### `PixmoCount`
- `build_pixmo_count_tsv()` downloads Flickr image URLs from `allenai/pixmo-count`, caches them as SHA256-named JPEGs under `$LMUData/images/PixmoCount/`, and drops unavailable images [evaluation_kit/dataset/pixmo_count.py:32-82]().
- `PixmoCount.evaluate()` calculates Mean Absolute Error (`mae`), Root Mean Squared Error (`rmse`), and Exact Match accuracy (`acc`), outputting detailed sidecars through `emit_counting_per_row` [evaluation_kit/dataset/pixmo_count.py:106-151]().

Sources: `evaluation_kit/dataset/countqa.py:21-136`, `evaluation_kit/dataset/pixmo_count.py:32-151`

---

## 4. Spatial Bench Scoring and Option Matching (`cal_scores.py` & `matching_func.py`)

Spatial reasoning benchmarks utilize specialized rule-based and metric calculation functions defined in `evaluation_kit/dataset/utils/spatial_bench/` [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:1-153]().

### Key Metrics in `cal_scores.py`
- `exact_match(pred, target)`: Computes strict string equality after strip and lower [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:18-21]().
- `mean_relative_accuracy(pred, target, start=0.5, end=0.95, interval=0.05)`: Computes Mean Relative Accuracy (MRA) across ten confidence thresholds ($\theta \in [0.50, 0.95]$) based on normalized absolute error [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:31-44]().
- `compute_na_score(df)`: Evaluates numerical-answer (NA) items using MRA [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:97-126]().
- `compute_caa_score(df_all)`: Computes Class-Adjusted Accuracy (CAA) for multiple-choice questions accounting for option count cardinality ($n_i$) [evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:129-153]().

### Robust Extraction in `matching_func.py`
`can_match_option(answer_text, choices=None)` extracts option letters ('A'..'F') from free-form model generations through a multi-step heuristic pipeline [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:41-48]():
1. Dynamic letter set bounding based on allowed choices [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:68-78]().
2. Block-level search for `<answer>...</answer>` tags [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:79-82]().
3. Tail anchor matching preceding `</answer>` or `</think>` tags [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:84-105]().
4. Scan of the last N lines following think blocks or within global tail windows [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:150-165]().
5. Phrase-style conclusion matching (e.g., `final answer: B`) [evaluation_kit/dataset/utils/spatial_bench/matching_func.py:168-178]().

```mermaid
graph TD
    A["RawModelPrediction"] --> B["can_match_option"]
    B --> C["CheckTagBlock"]
    C -->|Found| D["ExtractedOption"]
    C -->|Not Found| E["CheckTailAnchors"]
    E -->|Found| D
    E -->|Not Found| F["ScanLastLines"]
    F -->|Found| D
    F -->|Not Found| G["PhraseStyleConclusion"]
    G --> D
    D --> H["compute_mcq_score"]
    H --> I["HitIndicator"]

    sub: "Sources: evaluation_kit/dataset/utils/spatial_bench/matching_func.py:41-178, evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:79-94"
```

Sources: `evaluation_kit/dataset/utils/spatial_bench/cal_scores.py:1-153`, `evaluation_kit/dataset/utils/spatial_bench/matching_func.py:1-178`

---

# Page: Search and Browsing Benchmarks

# Search and Browsing Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/browsecomp_vl.py](evaluation_kit/dataset/browsecomp_vl.py)
- [evaluation_kit/dataset/freak.py](evaluation_kit/dataset/freak.py)
- [evaluation_kit/dataset/mmbrowsecomp.py](evaluation_kit/dataset/mmbrowsecomp.py)
- [evaluation_kit/dataset/mmsearch.py](evaluation_kit/dataset/mmsearch.py)
- [evaluation_kit/dataset/mmsearch_plus.py](evaluation_kit/dataset/mmsearch_plus.py)
- [evaluation_kit/dataset/realxbench.py](evaluation_kit/dataset/realxbench.py)
- [evaluation_kit/dataset/utils/mmbrowsecomp_judge.py](evaluation_kit/dataset/utils/mmbrowsecomp_judge.py)
- [evaluation_kit/dataset/utils/visbrowse_bench_judge.py](evaluation_kit/dataset/utils/visbrowse_bench_judge.py)
- [evaluation_kit/dataset/vdrbench.py](evaluation_kit/dataset/vdrbench.py)
- [evaluation_kit/dataset/visbrowse_bench.py](evaluation_kit/dataset/visbrowse_bench.py)

</details>



This section covers the architecture, data loading pipelines, decryption routines, prompt instructions, and evaluation metrics for the search-intensive and visual web-browsing benchmarks integrated into the OpenVLHarness evaluation kit (`evaluation_kit/dataset/`). These benchmarks evaluate an MLLM's ability to interleave perception, multi-step web search, webpage traversal, and deep visual reasoning.

---

## 1. Benchmark Overview & Inventory

The harness implements eight distinct search and browsing benchmarks. Each dataset integrates custom downloading/caching logic, normalization functions, and specialized grading pipelines (combining token-level F1, exact match, and LLM-as-a-judge protocols).

| Benchmark | Source / HuggingFace ID | Modality | Primary Evaluation Metric | Key Implementation Files |
| :--- | :--- | :--- | :--- | :--- |
| **MMSearch** | `CaraJ/MMSearch` [evaluation_kit/dataset/mmsearch.py:21-22]() | VQA + Search | Token F1 + HLE LLM Judge [evaluation_kit/dataset/mmsearch.py:153-167]() | `evaluation_kit/dataset/mmsearch.py` [evaluation_kit/dataset/mmsearch.py:1-177]() |
| **MMSearch-Plus** | `Cie1/MMSearch-Plus` [evaluation_kit/dataset/mmsearch_plus.py:35-36]() | VQA + Multi-image | Token F1, Exact Match, HLE Judge [evaluation_kit/dataset/mmsearch_plus.py:152-170]() | `evaluation_kit/dataset/mmsearch_plus.py` [evaluation_kit/dataset/mmsearch_plus.py:1-197]() |
| **BrowseComp-VL** | Alibaba DeepResearch (Sparse Git) [evaluation_kit/dataset/browsecomp_vl.py:61-64]() | Web Browsing + VQA | Binary HLE Judge Accuracy [evaluation_kit/dataset/browsecomp_vl.py:154-156]() | `evaluation_kit/dataset/browsecomp_vl.py` [evaluation_kit/dataset/browsecomp_vl.py:1-156]() |
| **MMBrowseComp** | `mmbrowsecomp/MMBrowseComp` [evaluation_kit/dataset/mmbrowsecomp.py:101-102]() | Multimodal Web | Checklist Score & Overall Correctness [evaluation_kit/dataset/utils/mmbrowsecomp_judge.py:55-125]() | `evaluation_kit/dataset/mmbrowsecomp.py`, `evaluation_kit/dataset/utils/mmbrowsecomp_judge.py` |
| **VisBrowseBench** | `Zhengbo-Zhang/VisBrowse-Bench` [evaluation_kit/dataset/visbrowse_bench.py:57-58]() | Visual-Native Browsing | Semantic Yes/No (VBB) & VDR Judge [evaluation_kit/dataset/visbrowse_bench.py:27-30]() | `evaluation_kit/dataset/visbrowse_bench.py`, `evaluation_kit/dataset/utils/visbrowse_bench_judge.py` |
| **VDRBench** | `Osilly/VDR-Bench-testmini` [evaluation_kit/dataset/vdrbench.py:31-33]() | Vision-DeepResearch | Token F1 + HLE Judge [evaluation_kit/dataset/vdrbench.py:138-150]() | `evaluation_kit/dataset/vdrbench.py` [evaluation_kit/dataset/vdrbench.py:1-191]() |
| **RealXBench** | `glowol/RealXBench` [evaluation_kit/dataset/realxbench.py:29-29]() | VQA (Perception/Search/Reason) | Token F1 + RealXBench Judge [evaluation_kit/dataset/realxbench.py:137-149]() | `evaluation_kit/dataset/realxbench.py` [evaluation_kit/dataset/realxbench.py:1-195]() |
| **FREAK** | `hansQAQ/FREAK` [evaluation_kit/dataset/freak.py:1-6]() | MCQ & Open-ended VQA | Accuracy / Verifier Grade [evaluation_kit/dataset/freak.py:96-110]() | `evaluation_kit/dataset/freak.py` [evaluation_kit/dataset/freak.py:1-179]() |

Sources: `evaluation_kit/dataset/mmsearch.py`, `evaluation_kit/dataset/mmsearch_plus.py`, `evaluation_kit/dataset/browsecomp_vl.py`, `evaluation_kit/dataset/mmbrowsecomp.py`, `evaluation_kit/dataset/visbrowse_bench.py`, `evaluation_kit/dataset/vdrbench.py`, `evaluation_kit/dataset/realxbench.py`, `evaluation_kit/dataset/freak.py`.

---

## 2. Dataset Implementation Architecture

### 2.1 MMSearch and MMSearch-Plus
Both benchmarks require models to verify claims against search results and provide concise answers using a strict answer-formatting instruction (`MMSEARCH_ANSWER_FORMAT_INSTRUCTION`) [evaluation_kit/dataset/mmsearch.py:169-177]().
* **MMSearch**: Loads via `_mmsearch_load_hf_dataset()`, handling cache corruption by falling back to `LMUDataRoot()` [evaluation_kit/dataset/mmsearch.py:24-63](). Answers are normalized by lowercasing, stripping punctuation, removing English articles ("a", "an", "the"), and collapsing whitespace [evaluation_kit/dataset/mmsearch.py:113-145]().
* **MMSearch-Plus**: Uses an encrypted HuggingFace repository (`Cie1/MMSearch-Plus`) with canary `"MMSearch-Plus"` [evaluation_kit/dataset/mmsearch_plus.py:35-36](). Text fields (`question`, `video_url`, `arxiv_id`, `answer`) are decrypted using SHA-256 key derivation (`_derive_key` and `_decrypt_text`) [evaluation_kit/dataset/mmsearch_plus.py:48-64]() before tokenizing and evaluating via set-based F1 [evaluation_kit/dataset/mmsearch_plus.py:152-165]().

Sources: `evaluation_kit/dataset/mmsearch.py`, `evaluation_kit/dataset/mmsearch_plus.py`.

### 2.2 BrowseComp-VL and MMBrowseComp
* **BrowseComp-VL**: Materializes data dynamically via `_ensure_browsecompvl_data()` [evaluation_kit/dataset/browsecomp_vl.py:37-151](). It performs a sparse Git clone of the upstream `DeepResearch` repository (`WebAgent/WebWatcher/browsecomp-vl/`), extracts tar archives (`level1.tar`, `level2.tar`), and merges them into a standardized TSV file (`BrowseCompVL.tsv`) with categorical L1/L2 domain tags [evaluation_kit/dataset/browsecomp_vl.py:54-150]().
* **MMBrowseComp**: Loads JSONL files (via environment variable `MMBROWSECOMP_JSONL` or local discovery paths) and resolves image paths, base64 strings (`data:image/...`), and URLs through `_resolve_to_local_path()` [evaluation_kit/dataset/mmbrowsecomp.py:34-93](). It supports custom row limits and random sampling modes (`MMBROWSECOMP_MAX_SAMPLES`, `MMBROWSECOMP_SAMPLE_MODE`) [evaluation_kit/dataset/mmbrowsecomp.py:152-168]().

Sources: `evaluation_kit/dataset/browsecomp_vl.py`, `evaluation_kit/dataset/mmbrowsecomp.py`.

### 2.3 VisBrowseBench and VDRBench
* **VisBrowseBench**: A visual-native web browsing benchmark (`Zhengbo-Zhang/VisBrowse-Bench`) containing encrypted canary records [evaluation_kit/dataset/visbrowse_bench.py:1-31](). It decrypts records per-item via SHA-256 XOR derivation using the `canary` string as the password [evaluation_kit/dataset/visbrowse_bench.py:112-123](). Images are fetched from GitHub raw pointers on first build [evaluation_kit/dataset/visbrowse_bench.py:8-11]().
* **VDRBench**: Integrates `Osilly/VDR-Bench-testmini` [evaluation_kit/dataset/vdrbench.py:31-33](). Sample IDs encode difficulty (`base`, `hard`, `hard1`) and category (Game, Art&Music, Sci&Tech, Sports, Nature, etc.) [evaluation_kit/dataset/vdrbench.py:6-8](). Evaluation uses token-level F1 and HLE-style LLM judging [evaluation_kit/dataset/vdrbench.py:10-11]().

Sources: `evaluation_kit/dataset/visbrowse_bench.py`, `evaluation_kit/dataset/vdrbench.py`.

### 2.4 RealXBench and FREAK
* **RealXBench**: Loads `glowol/RealXBench` [evaluation_kit/dataset/realxbench.py:29](), exposing binary task flags (`perception`, `search`, `reason`) combined into a task type label (`_task_type_label`) [evaluation_kit/dataset/realxbench.py:5-7, 164-174]().
* **FREAK**: Implements two dataset classes: `FREAKMCQDataset` (multiple-choice questions with dynamically shuffled options converted into A, B, C, D columns) [evaluation_kit/dataset/freak.py:22-63]() and `FREAKVQADataset` (open-ended VQA requiring strict LLM verification via `QUESTION_QUALITY_PROMPT_EN_NO_COT`) [evaluation_kit/dataset/freak.py:114-173]().

Sources: `evaluation_kit/dataset/realxbench.py`, `evaluation_kit/dataset/freak.py`.

---

## 3. Data Flow & Evaluation Bridge

The following diagram bridges the natural language dataset space to the concrete Python code entities responsible for loading, decryption, and evaluation execution across the search and browsing benchmarks.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"] --> sub6["CodeEntitySpace"]

    sub5_1["MMSearch / MMSearch-Plus HF Dataset"] --> sub6_1["_mmsearch_load_hf_dataset() / _load_hf_dataset()"]
    sub5_2["VisBrowseBench Encrypted Canary"] --> sub6_2["_decrypt() / _derive_key() in visbrowse_bench.py"]
    sub5_3["BrowseComp-VL Sparse Git / Tar"] --> sub6_3["_ensure_browsecompvl_data() in browsecomp_vl.py"]
    sub5_4["MMBrowseComp JSONL / Images"] --> sub6_4["_resolve_to_local_path() in mmbrowsecomp.py"]

    sub6_1 --> sub6_5["ImageBaseDataset Subclasses"]
    sub6_2 --> sub6_5
    sub6_3 --> sub6_5
    sub6_4 --> sub6_5

    sub6_5 --> sub6_6["evaluate() method execution"]
    sub6_6 --> sub6_7["_f1_score() / HLEJudge / MMBrowseCompJudge"]

    classDef default stroke:#333,fill:#fff;
```
*Sources: `evaluation_kit/dataset/mmsearch.py`, `evaluation_kit/dataset/mmsearch_plus.py`, `evaluation_kit/dataset/visbrowse_bench.py`, `evaluation_kit/dataset/browsecomp_vl.py`, `evaluation_kit/dataset/mmbrowsecomp.py`*

---

## 4. Judge Protocols and Scoring Pipelines

Evaluation results are processed through specialized evaluation loops that normalize model predictions, extract final answers via regular expressions, and query LLM judges with caching support.

```mermaid
graph TD
    sub1["InferenceOutput"] --> sub2["_extract_answer() / extract_answer_from_item()"]
    sub2 --> sub3["NormalizePrediction (lowercase, strip punc, articles)"]
    sub3 --> sub4["ComputeMetrics (Token F1 / Exact Match / Hit Rate)"]
    
    sub3 --> sub5["LLMJudgeEvaluation"]
    sub5 --> sub6["build_judge() in utils/__init__.py"]
    sub6 --> sub7["Judge Prompt Selection"]
    
    sub7 --> sub8["HLE_JUDGE_PROMPT (MMSearch, MMSearch-Plus, VDRBench, BCVL)"]
    sub7 --> sub9["VISBROWSE_BENCH_JUDGE_PROMPT (VisBrowse-Bench)"]
    sub7 --> sub10["construct_judge_prompt() (MMBrowseComp)"]
    sub7 --> sub11["QUESTION_QUALITY_PROMPT_EN_NO_COT (FREAK VQA)"]

    sub8 --> sub12["parse_hle_judgement()"]
    sub9 --> sub13["parse_visbrowse_bench_verdict()"]
    sub10 --> sub14["parse_judge_response()"]
    sub11 --> sub15["_parse_judgment()"]

    classDef default stroke:#333,fill:#fff;
```
*Sources: `evaluation_kit/dataset/mmsearch.py`, `evaluation_kit/dataset/vdrbench.py`, `evaluation_kit/dataset/visbrowse_bench.py`, `evaluation_kit/dataset/utils/visbrowse_bench_judge.py`, `evaluation_kit/dataset/utils/mmbrowsecomp_judge.py`, `evaluation_kit/dataset/freak.py`*

### Key Evaluation Functions
* **Answer Extraction**: Most search benchmarks use regex patterns searching for `Answer: <text>` to isolate the model's final conclusion from its Chain-of-Thought reasoning block [evaluation_kit/dataset/vdrbench.py:152-159]().
* **LLM Judge Caching**: Guard decorators (`guard_cache`, `require_judge`) prevent redundant API calls during multi-run evaluations across datasets [evaluation_kit/dataset/vdrbench.py:27]().
* **MMBrowseComp Checklist Scoring**: Evaluates models against both a reference checklist (vector of fulfilled constraints) and overall correctness (`OVERALL_CORRECTNESS: YES/NO`) [evaluation_kit/dataset/utils/mmbrowsecomp_judge.py:72-102]().

Sources: `evaluation_kit/dataset/vdrbench.py`, `evaluation_kit/dataset/utils/mmbrowsecomp_judge.py`, `evaluation_kit/dataset/freak.py`.

---

# Page: Dataset Preparation Scripts

# Dataset Preparation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/api/__init__.py](evaluation_kit/dataset/api/__init__.py)
- [evaluation_kit/dataset/fscd.py](evaluation_kit/dataset/fscd.py)
- [evaluation_kit/dataset/lvis.py](evaluation_kit/dataset/lvis.py)
- [evaluation_kit/dataset/scripts/build_hf_release.py](evaluation_kit/dataset/scripts/build_hf_release.py)
- [evaluation_kit/dataset/scripts/prepare_fsc147.py](evaluation_kit/dataset/scripts/prepare_fsc147.py)
- [evaluation_kit/dataset/scripts/prepare_fscd147_box.py](evaluation_kit/dataset/scripts/prepare_fscd147_box.py)
- [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py](evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py)
- [evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py](evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py)
- [evaluation_kit/dataset/scripts/prepare_lvis_positive_only.py](evaluation_kit/dataset/scripts/prepare_lvis_positive_only.py)
- [evaluation_kit/dataset/scripts/prepare_odinw.py](evaluation_kit/dataset/scripts/prepare_odinw.py)
- [evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py](evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py)

</details>



This section details the dataset preparation scripts located under `evaluation_kit/dataset/scripts/` [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:1-32](). These Python modules transform raw upstream datasets (FSC-147, FSCD-LVIS, ODinW-13, LVIS v1) into standardized TSV files consumed by the OpenVLHarness evaluation engine (`$LMUData`) [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:4-29](). They also include release-building scripts to package data for HuggingFace distribution [evaluation_kit/dataset/scripts/build_hf_release.py:1-21]().

---

## 1. Overview of Preparation Architecture

The preparation subsystem standardizes disparate benchmark schemas (COCO JSON, custom counting JSONs, and GLIP config YAMLs) into flat tabular structures. Each output row contains a unique `index`, relative `image_path`, formatted `question`, and serialized JSON or numeric `answer` [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:138-151]().

```mermaid
graph TD
    sub5["RawDatasets"] -->|evaluation_kit/dataset/scripts/prepare_fsc147.py:25-100| sub6["FSC147TSVs"]
    sub7["FSCDLVISRaw"] -->|evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:161-196| sub8["FSCDLVISBoxTSVs"]
    sub7 -->|evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:159-198| sub9["FSCDLVISCountTSVs"]
    sub10["FSCD147Data"] -->|evaluation_kit/dataset/scripts/prepare_fscd147_box.py:169-195| sub11["FSCD147BoxTSVs"]
```

Sources: `evaluation_kit/dataset/scripts/prepare_fsc147.py:25-100` [evaluation_kit/dataset/scripts/prepare_fsc147.py:25-100](), `evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:161-196` [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:161-196](), `evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:159-198` [evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:159-198](), `evaluation_kit/dataset/scripts/prepare_fscd147_box.py:169-195` [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:169-195]().

---

## 2. Counting and Grounding Datasets (FSC147 and FSCD-LVIS/147)

### FSC-147 Counting Scripts
`prepare_fsc147.py` parses `FSC-147-D.json` and `annotation_FSC147_384.json` to generate train, val, and test TSVs for counting evaluation [evaluation_kit/dataset/scripts/prepare_fsc147.py:25-96](). 
- Copies source images into `${LMUData}/images/FSC147/` [evaluation_kit/dataset/scripts/prepare_fsc147.py:47-54]().
- Derives ground-truth counts from point annotation lists [evaluation_kit/dataset/scripts/prepare_fsc147.py:68-70]().
- Constructs singular-form questions via `text_description_singular` [evaluation_kit/dataset/scripts/prepare_fsc147.py:72-78]().

### FSCD-147 and FSCD-LVIS Bounding Box Scripts
- **`prepare_fscd147_box.py`**: Emits val and test detection TSVs for FSCD-147 (`FSCD_147_bbox_val.tsv`, `FSCD_147_bbox_test.tsv`) [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:16-18](). Train split is skipped due to lack of detection bounding boxes (only point annotations exist) [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:20-22](). It normalizes bounding boxes to a `0-1000` scale using `bbox_xywh_to_normalised_xyxy` [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:54-57]() and preserves exemplar boxes as metadata [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:40-42]().
- **`prepare_fscdlvis_box.py` & `prepare_fscdlvis_count.py`**: Process the canonical seen and unseen splits for FSCD-LVIS [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:6-14](). They handle duplicate image entries in `instances_test.json` by deduplicating on `image_id` [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:19-21]() and output TSVs with columns for `category_id`, `category_name`, and normalized grounding targets or integer counts [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:138-151](), [evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:138-149]().

Sources: `evaluation_kit/dataset/scripts/prepare_fsc147.py:25-96` [evaluation_kit/dataset/scripts/prepare_fsc147.py:25-96](), `evaluation_kit/dataset/scripts/prepare_fscd147_box.py:16-57` [evaluation_kit/dataset/scripts/prepare_fscd147_box.py:16-57](), `evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:6-21` [evaluation_kit/dataset/scripts/prepare_fscdlvis_box.py:6-21](), `evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:10-44` [evaluation_kit/dataset/scripts/prepare_fscdlvis_count.py:10-44]().

---

## 3. Object Detection and Grounding Protocols (ODinW & LVIS)

The harness supports multiple ingestion paradigms for object detection benchmarks like ODinW-13 and LVIS v1.

```mermaid
graph TD
    sub12["GLIPConfigYAMLs"] -->|evaluation_kit/dataset/scripts/prepare_odinw.py:66-94| sub13["parse_glip_config"]
    sub13 -->|evaluation_kit/dataset/scripts/prepare_odinw.py:143-194| sub14["process_domain_split_full"]
    sub15["Qwen3ProtocolPrompt"] -->|evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:142-165| sub16["process_domain_split_qwen3"]
    sub17["HuggingFaceRelease"] -->|evaluation_kit/dataset/scripts/build_hf_release.py:59-75| sub18["build_images"]
    sub17 -->|evaluation_kit/dataset/scripts/build_hf_release.py:78-100| sub19["build_glip"]
```

Sources: `evaluation_kit/dataset/scripts/prepare_odinw.py:66-194` [evaluation_kit/dataset/scripts/prepare_odinw.py:66-194](), `evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:142-165` [evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:142-165](), `evaluation_kit/dataset/scripts/build_hf_release.py:59-100` [evaluation_kit/dataset/scripts/build_hf_release.py:59-100]().

### Full-Detection and Qwen Protocols
- **`prepare_odinw.py`**: Iterates through ODinW-13 and ODinW-35 domain configurations defined in GLIP YAML files via `parse_glip_config` [evaluation_kit/dataset/scripts/prepare_odinw.py:66-94](). It generates full-detection rows matching every image against every category within a domain (`process_domain_split_full`) [evaluation_kit/dataset/scripts/prepare_odinw.py:143-148]().
- **`prepare_odinw_qwen3.py`**: Implements the Qwen3-VL protocol where all dataset classes are merged into a single prompt per image, expecting a JSON response containing `{"bbox_2d", "label"}` objects [evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:11-21]().
- **`prepare_lvis_positive_only.py`**: Converts LVIS v1 annotations into positive-only evaluation TSVs while migrating images from COCO split directories into a flat `${LMUData}/images/LVIS/` directory [evaluation_kit/dataset/scripts/prepare_lvis_positive_only.py:2-25]().

Sources: `evaluation_kit/dataset/scripts/prepare_odinw.py:66-148` [evaluation_kit/dataset/scripts/prepare_odinw.py:66-148](), `evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:11-21` [evaluation_kit/dataset/scripts/prepare_odinw_qwen3.py:11-21](), `evaluation_kit/dataset/scripts/prepare_lvis_positive_only.py:2-25` [evaluation_kit/dataset/scripts/prepare_lvis_positive_only.py:2-25]().

---

## 4. HuggingFace Release Builder

The `build_hf_release.py` script packages processed evaluation assets into a staging directory for deployment to HuggingFace Hub repositories [evaluation_kit/dataset/scripts/build_hf_release.py:1-21]().

- **Image Archiving**: `build_images` scans split TSVs, collects referenced image paths per dataset folder, and compresses them into uncompressed zip archives (`ZIP_STORED`) to optimize sequential read performance during evaluation [evaluation_kit/dataset/scripts/build_hf_release.py:59-75]().
- **GLIP Embedding**: `build_glip` extracts validation and test registries from ODinW configuration YAMLs and packs them alongside COCO annotation files into `GLIP.zip` [evaluation_kit/dataset/scripts/build_glip.py:78-100]().
- **Dataset Card Generation**: `write_card` automatically constructs a `README.md` dataset card containing configuration definitions, row counts, and licensing metadata [evaluation_kit/dataset/scripts/build_hf_release.py:102-156]().

Sources: `evaluation_kit/dataset/scripts/build_hf_release.py:1-156` [evaluation_kit/dataset/scripts/build_hf_release.py:1-156]().

---

# Page: Judges and Scoring

# Judges and Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/api/base.py](evaluation_kit/dataset/api/base.py)
- [evaluation_kit/dataset/api/gpt.py](evaluation_kit/dataset/api/gpt.py)
- [evaluation_kit/dataset/api/hf_chat_model.py](evaluation_kit/dataset/api/hf_chat_model.py)
- [evaluation_kit/dataset/mmsibench.py](evaluation_kit/dataset/mmsibench.py)
- [evaluation_kit/dataset/utils/__init__.py](evaluation_kit/dataset/utils/__init__.py)
- [evaluation_kit/dataset/utils/fsc147.py](evaluation_kit/dataset/utils/fsc147.py)
- [evaluation_kit/dataset/utils/hle_judge.py](evaluation_kit/dataset/utils/hle_judge.py)
- [evaluation_kit/dataset/utils/judge_cache.py](evaluation_kit/dataset/utils/judge_cache.py)
- [evaluation_kit/dataset/utils/judge_rs.py](evaluation_kit/dataset/utils/judge_rs.py)
- [evaluation_kit/dataset/utils/judge_util.py](evaluation_kit/dataset/utils/judge_util.py)
- [evaluation_kit/dataset/utils/judge_vdr.py](evaluation_kit/dataset/utils/judge_vdr.py)
- [evaluation_kit/dataset/utils/multiple_choice.py](evaluation_kit/dataset/utils/multiple_choice.py)
- [evaluation_kit/dataset/utils/simplevqa.py](evaluation_kit/dataset/utils/simplevqa.py)
- [evaluation_kit/dataset/utils/spatial_bench/llm_extract.py](evaluation_kit/dataset/utils/spatial_bench/llm_extract.py)
- [evaluation_kit/dataset/utils/verifier.py](evaluation_kit/dataset/utils/verifier.py)
- [evaluation_kit/dataset/utils/vqa_judge.py](evaluation_kit/dataset/utils/vqa_judge.py)
- [evaluation_kit/utils/judge_utils.py](evaluation_kit/utils/judge_utils.py)
- [evaluation_kit/utils/matching_util.py](evaluation_kit/utils/matching_util.py)
- [openvlharness/services/tools/sam3_segment/install.sh](openvlharness/services/tools/sam3_segment/install.sh)
- [tests/evaluation/test_evaluator_scoring.py](tests/evaluation/test_evaluator_scoring.py)
- [tests/evaluation/test_judge_cache.py](tests/evaluation/test_judge_cache.py)
- [tests/evaluation/test_judge_key.py](tests/evaluation/test_judge_key.py)
- [tests/evaluation/test_judge_presets.py](tests/evaluation/test_judge_presets.py)

</details>



## Purpose and Scope
This page details the evaluation and scoring architecture in OpenVLHarness, focusing on LLM-as-a-judge protocols (HLE, Judge_RS, Judge_VDR), API client wrappers, cache fingerprinting (`guard_cache`), pre-check enforcement, and rule-based fallback metrics.

Sources:
- `evaluation_kit/dataset/utils/judge_cache.py:1-125`
- `evaluation_kit/dataset/utils/hle_judge.py:1-152`

---

## 1. LLM Judge Protocols
OpenVLHarness integrates three primary LLM judge protocols alongside specialized extraction and matching engines to evaluate complex natural language and multimodal generations.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]

    NL1[""HLE-StylePromptJSONOutput""] -->|ParsedBy| CE1[""evaluation_kit/dataset/utils/hle_judge.py:parse_hle_judgement""]
    NL2[""MMSearch-R110-RuleXML""] -->|ParsedBy| CE2[""evaluation_kit/dataset/utils/judge_rs.py:parse_judge_rs_judgement""]
    NL3[""Vision-DeepResearchPlaintext""] -->|ParsedBy| CE3[""evaluation_kit/dataset/utils/judge_vdr.py:parse_judge_vdr_judgement""]
    NL4[""GenericExtractSpatialGrade""] -->|ParsedBy| CE4[""evaluation_kit/dataset/utils/spatial_bench/llm_extract.py:call_llm_extract""]

    CE1 --> RunHLE[""evaluation_kit/dataset/utils/hle_judge.py:grade_with_hle_judge""]
    CE2 --> RunRS[""evaluation_kit/dataset/utils/judge_rs.py""]
    CE3 --> RunVDR[""evaluation_kit/dataset/utils/judge_vdr.py:grade_with_judge_vdr""]
    CE4 --> RunExt[""evaluation_kit/dataset/utils/spatial_bench/llm_extract.py:extract_ans_by_llm""]
```
*Figure 1: Bridging Natural Language Judge Protocols to Code Entity Implementation Spaces.*

Sources:
- `evaluation_kit/dataset/utils/hle_judge.py:1-152`
- `evaluation_kit/dataset/utils/judge_rs.py:1-135`
- `evaluation_kit/dataset/utils/judge_vdr.py:1-159`
- `evaluation_kit/dataset/utils/spatial_bench/llm_extract.py:14-110`

### HLE Judge Protocol
The HLE judge protocol (`HLE_JUDGE_PROMPT`) requests a strict JSON object containing `extracted_final_answer`, `reasoning`, `correct` (`yes`/`no`), `confidence`, and `strict` flags [evaluation_kit/dataset/utils/hle_judge.py:27-52](). 
- `parse_hle_judgement`: Locates and parses the JSON structure via regular expressions `\{[\s\S]*\}` [evaluation_kit/dataset/utils/hle_judge.py:62-92](). Falls back to scanning for bare `yes`/`no` tokens [evaluation_kit/dataset/utils/hle_judge.py:94-100]().
- `grade_with_hle_judge`: Flattens multi-level list ground truths and executes retry loops against the LLM model client [evaluation_kit/dataset/utils/hle_judge.py:104-151]().

Sources:
- `evaluation_kit/dataset/utils/hle_judge.py:27-152`

### Judge_RS (MMSearch-R1) Protocol
Judge_RS (`JUDGE_RS_SYSTEM_PROMPT`) implements a 10-rule semantic-equivalence checklist requiring XML output (`<judge>Yes/No</judge>` and `<reason>`) [evaluation_kit/dataset/utils/judge_rs.py:28-41]() [evaluation_kit/dataset/utils/judge_rs.py:64]().
- `parse_judge_rs_judgement`: Extracts XML tags, falling back through first-line matches, first words, and exclusive body token scans [evaluation_kit/dataset/utils/judge_rs.py:78-135]().

Sources:
- `evaluation_kit/dataset/utils/judge_rs.py:28-135`

### Judge_VDR (Vision-DeepResearch) Protocol
Judge_VDR (`JUDGE_VDR_PROMPT`) evaluates whether a deep research report contains the correct answer anywhere in its content using a plain-text format (`correct: [yes/no] reasoning: [...]`) [evaluation_kit/dataset/utils/judge_vdr.py:28-40]() [evaluation_kit/dataset/utils/judge_vdr.py:46]().
- `parse_judge_vdr_judgement`: Uses regex patterns (`_CORRECT_LINE_RE` and `_REASONING_LINE_RE`) to isolate verdicts with multi-layer fallback support [evaluation_kit/dataset/utils/judge_vdr.py:58-135]().

Sources:
- `evaluation_kit/dataset/utils/judge_vdr.py:28-135`

---

## 2. Judge API Clients and Configuration
Judge models communicate via OpenAI-compatible API wrappers.

```mermaid
graph TD
    sub7["ConfigEnvironmentSpace"]
    sub8["APIClientCodeSpace"]

    CF1[""configs/judge.yaml""] -->|ParsedBy| AC1[""evaluation_kit/utils/judge_utils.py:load_judge_config""]
    AC1 -->|KeyValidation| AC2[""evaluation_kit/dataset/api/gpt.py:openai_judge_key""]
    AC2 -->|Instantiates| AC3[""evaluation_kit/dataset/api/gpt.py:OpenAIWrapper""]
    AC3 -->|TokenCapControl| AC4[""evaluation_kit/dataset/utils/judge_util.py:resolve_judge_max_tokens""]
    AC4 -->|FactoryMethod| AC5[""evaluation_kit/dataset/utils/judge_util.py:build_judge""]
```
*Figure 2: Configuration to API Client Instantiation Pipeline.*

### Key Management and Client Wrappers
- `openai_judge_key`: Safely resolves the API key, falling back to `OPENAI_API_KEY`. If the key placeholder is `'empty'`, it ensures credentials are only sent to official OpenAI endpoints (`api.openai.com`), preventing accidental key leaks to arbitrary custom endpoints [evaluation_kit/dataset/api/gpt.py:12-26]().
- `OpenAIWrapper`: Manages communication with OpenAI-compatible endpoints supporting retry loops, timeouts, and multi-modal message preprocessing [evaluation_kit/dataset/api/gpt.py:50-170]() [evaluation_kit/dataset/api/base.py:15-180]().
- `build_judge`: Translates yaml-facing `judge_max_tokens` settings into `max_tokens` arguments and initializes either `HFChatModel` or `OpenAIWrapper` based on the specified model ID [evaluation_kit/dataset/utils/judge_util.py:35-76](). Defaults to `JUDGE_MAX_TOKENS_DEFAULT = 2048` [evaluation_kit/dataset/utils/judge_util.py:13]().

Sources:
- `evaluation_kit/dataset/api/gpt.py:12-170`
- `evaluation_kit/dataset/api/base.py:15-180`
- `evaluation_kit/dataset/utils/judge_util.py:13-76`

---

## 3. Caching and Fingerprinting System
To prevent redundant LLM judge API calls across evaluation runs, OpenVLHarness implements sidecar fingerprinting and cache validation.

```mermaid
graph TD
    Start[""guard_cache""] --> CheckExists[""Does cache_path exist?""]
    CheckExists -->|No| WriteFingerprint[""Write new <cache>.fingerprint.json""]
    CheckExists -->|Yes| CheckSidecar[""Does .fingerprint.json exist?""]
    
    CheckSidecar -->|No| RuleBased[""Is rule-based judge?""]
    RuleBased -->|Yes| DeleteCache[""Delete cache file & recompute""]
    RuleBased -->|No| WarnReuse[""Log warning & keep unverified cache""]

    CheckSidecar -->|Yes| CompareMeta[""Compare judge model and prompt""]
    CompareMeta -->|Changed| DeleteCache
    CompareMeta -->|Unchanged| CheckRows[""Compute prediction hashes for current rows""]
    
    CheckRows --> DropStale[""Drop modified row keys from cache dict""]
    DropStale --> UpdateSidecar[""Update fingerprint sidecar""]
```
*Figure 3: Cache Verification and Invalidation Flow in `guard_cache`.*

### Key Functions
- `prediction_hashes`: Maps row keys to the first 16 hex characters of `sha256(str(prediction))` [evaluation_kit/dataset/utils/judge_cache.py:27-32]().
- `guard_cache`: Validates cached evaluation results against current model predictions, judge models, and prompt names stored in `<cache>.fingerprint.json` [evaluation_kit/dataset/utils/judge_cache.py:35-98](). Stale rows are selectively dropped from pickled dictionaries [evaluation_kit/dataset/utils/judge_cache.py:83-91]().

Sources:
- `evaluation_kit/dataset/utils/judge_cache.py:1-98`

---

## 4. Pre-checks and Rule-Based Scoring
Certain benchmarks and evaluators enforce mandatory judge pre-checks or operate purely via deterministic heuristics without calling any LLM judge.

- `require_judge` / `require_judge_for`: Inspects `REQUIRES_LLM_JUDGE` flags on dataset classes and raises a `ValueError` if an LLM-judged benchmark is evaluated without configuring an explicit judge file (e.g., `--judge-config configs/judge.yaml`) [evaluation_kit/dataset/utils/judge_cache.py:101-124]().
- Counting Metrics (`parse_count`, `extract_integer_from_prediction`): Implements deterministic rule-based parsing for counting benchmarks (e.g., `FSC147`, `PixmoCount`, `CountQA`) that extracts final integer values from `\boxed{...}` or trailing numbers without engaging any language model judge [evaluation_kit/dataset/utils/fsc147.py:13-96]() [tests/evaluation/test_evaluator_scoring.py:50-61]().

Sources:
- `evaluation_kit/dataset/utils/judge_cache.py:101-125`
- `evaluation_kit/dataset/utils/fsc147.py:13-96`
- `tests/evaluation/test_evaluator_scoring.py:38-61`

---

# Page: Shared Helpers (smp/, utils/, eval_injection)

# Shared Helpers (smp/, utils/, eval_injection)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/utils/vqa_eval.py](evaluation_kit/dataset/utils/vqa_eval.py)
- [evaluation_kit/smp/file.py](evaluation_kit/smp/file.py)
- [evaluation_kit/smp/log.py](evaluation_kit/smp/log.py)
- [evaluation_kit/smp/misc.py](evaluation_kit/smp/misc.py)
- [evaluation_kit/smp/vlm.py](evaluation_kit/smp/vlm.py)
- [evaluation_kit/tools.py](evaluation_kit/tools.py)
- [evaluation_kit/utils/__init__.py](evaluation_kit/utils/__init__.py)
- [evaluation_kit/utils/eval_injection/__init__.py](evaluation_kit/utils/eval_injection/__init__.py)

</details>



The evaluation kit within OpenVLHarness relies on a robust set of shared helper modules designed to handle file serialization, image manipulation, logging, VQA metrics evaluation, dataset localization, and trajectory result injection. Many of these foundational utilities originate from VLMEvalKit and have been adapted and extended to support OpenVLHarness's agent-based execution and trajectory recording architecture.

---

## 1. Simple Multimodal Processing (`smp/`)

The `smp` module provides low-level file management, multimodal image processing, logging, and miscellaneous python utilities used across benchmarks and evaluation adapters.

### File Serialization and Localization (`file.py`)
`file.py` implements unified loaders and dumpers (`load` and `dump`) supporting JSON, JSONL, Pickle, CSV, TSV, and Excel formats with automatic fallbacks [evaluation_kit/smp/file.py:114-191](). It includes `NumpyEncoder` to seamlessly serialize NumPy arrays and numeric scalar types [evaluation_kit/smp/file.py:94-110](). 

For multimodal datasets, `localize_df` scans dataset records, decodes base64 strings or remote references via multi-processing pools (`decode_img_omni`), and stores them locally under the directory specified by `LMUDataRoot()` [evaluation_kit/smp/file.py:35-78]().

### Vimodal Image Manipulation (`vlm.py`)
`vlm.py` wraps PIL-based image utilities, supporting AVIF via plugin registration (`pillow_avif`) [evaluation_kit/smp/vlm.py:9-12](). Key capabilities include:
* **Rescaling & Concatenation**: `rescale_img` and `concat_images_vlmeval` [evaluation_kit/smp/vlm.py:15-54]().
* **Base64 Encoding/Decoding**: `encode_image_to_base64` handles dynamic size clamping based on `VLMEVAL_MAX_IMAGE_SIZE` and minimum edge constraints [evaluation_kit/smp/vlm.py:99-139](). `decode_base64_to_image` converts base64 payloads back to PIL images [evaluation_kit/smp/vlm.py:147-154]().

### Miscellaneous Helpers and Logging (`misc.py`, `log.py`)
* `misc.py`: Provides type checking (`istype`), timestamp generation (`timestr`), dictionary deep merging (`dict_merge`), and distributed rank discovery (`get_rank_and_world_size`) [evaluation_kit/smp/misc.py:49-130]().
* `log.py`: Configures standard streams and rank-aware file logging via `get_logger`, avoiding duplicate handler attachments [evaluation_kit/smp/log.py:11-45]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DatasetDataframeLoad"]
        B["Base64ImagePayload"]
        C["ResultSerialization"]
    end

    subgraph "CodeEntitySpace"
        D["load_fn[evaluation_kit/smp/file.py:187-191]"]
        E["localize_df[evaluation_kit/smp/file.py:35-69]"]
        F["decode_base64_to_image[evaluation_kit/smp/vlm.py:147-154]"]
        G["dump_fn[evaluation_kit/smp/file.py:114-148]"]
    end

    A --> D --> E
    B --> F
    C --> G
```

Sources: `evaluation_kit/smp/file.py`, `evaluation_kit/smp/vlm.py`, `evaluation_kit/smp/misc.py`, `evaluation_kit/smp/log.py`

---

## 2. Evaluation Result Injection (`eval_injection/`)

The `eval_injection` package maps individual dataset evaluation outcomes directly into execution trajectory JSON files (`<work_dir>/full_trajectories/<idx>.json`) [evaluation_kit/utils/eval_injection/__init__.py:1-11](). 

### MRO-Based Adapter Registry
Instead of statically importing every dataset implementation at startup, adapters are bound by class name in `_REGISTRY` [evaluation_kit/utils/eval_injection/__init__.py:8-130](). When merging results, `_lookup(dataset_obj)` walks the Python Method Resolution Order (`__mro__`) of the dataset object to locate the most specific matching adapter [evaluation_kit/utils/eval_injection/__init__.py:133-138]().

```python
# Example mapping structure in evaluation_kit/utils/eval_injection/__init__.py
_REGISTRY: Dict[str, Tuple[Callable, Dict[str, Any]]] = {
    "ImageMCQDataset": (_adapters.mcq_result_adapter, {"correct_col": "hit", "raw_cols": ["log", "extracted", "pred_extracted"]}),
    "ImageYORNDataset": (_adapters.mcq_result_adapter, {"correct_col": "score", "raw_cols": ["extracted", "answer"]}),
    "FSC147Dataset": (_adapters.counting_adapter, {}),
    "SimpleVQA": (_adapters.simplevqa_adapter, {}),
}
```

### Trajectory Merge Workflow
`merge_eval_into_trajectories` reads the score table generated by `dataset.evaluate(...)`, invokes the mapped adapter function, and injects an `eval` sub-dictionary containing `correct`, `score`, and `raw` fields into each instance's full trajectory file [evaluation_kit/utils/eval_injection/__init__.py:141-185]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["DatasetExecutionResults"]
        I["FullTrajectoryJSONFiles"]
    end

    subgraph "CodeEntitySpace"
        J["merge_eval_into_trajectories[evaluation_kit/utils/eval_injection/__init__.py:141-185]"]
        K["_lookup[evaluation_kit/utils/eval_injection/__init__.py:133-138]"]
        L["mcq_result_adapter[evaluation_kit/utils/eval_injection/adapters.py]"]
        M["counting_adapter[evaluation_kit/utils/eval_injection/adapters.py]"]
    end

    H --> J
    J --> K
    K --> L
    K --> M
    L --> I
    M --> I
```

Sources: `evaluation_kit/utils/eval_injection/__init__.py`

---

## 3. Evaluation Utilities & Tools (`utils/`, `tools.py`)

Additional evaluation support modules provide VQA scoring metrics, answer matching heuristics, and file localization wrappers.

### VQA Metrics & Relaxed Correctness (`vqa_eval.py`)
`vqa_eval.py` houses benchmark-specific evaluation scoring functions, including:
* `hit_calculate`: Computes dataset-specific accuracy metrics (e.g., ANLS for DocVQA/InfoVQA, max-match for ChartQA/OCRVQA) [evaluation_kit/dataset/utils/vqa_eval.py:162-171]().
* `relaxed_correctness`: Tolerates numeric estimation errors within a configurable `max_relative_change` ratio (default 5%) per Pix2Struct guidelines [evaluation_kit/dataset/utils/vqa_eval.py:174-204]().
* `_process_digit_article`: Normalizes strings by stripping articles and converting text number words (e.g., "three") into digits [evaluation_kit/dataset/utils/vqa_eval.py:11-159]().

### Localization Tools (`tools.py`)
`tools.py` exposes a high-level `LOCALIZE` entrypoint that loads tabular benchmark files, resolves multi-modal payloads into local storage via `localize_df`, and writes out updated local references [evaluation_kit/tools.py:5-13]().

Sources: `evaluation_kit/dataset/utils/vqa_eval.py`, `evaluation_kit/tools.py`, `evaluation_kit/utils/__init__.py`

---

# Page: Testing, Validation, and CI

# Testing, Validation, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/README.md](tests/README.md)
- [tests/fixtures/README.md](tests/fixtures/README.md)
- [tests/test_config_validation.py](tests/test_config_validation.py)
- [tests/test_local_tools.py](tests/test_local_tools.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the quality infrastructure, test suites, regression testing, and Continuous Integration (CI) pipelines for `OpenVLHarness`. The testing system ensures that agent configurations, tool backends, model protocol adapters, and evaluation runners maintain strict correctness, backward compatibility, and offline test execution guarantees.

For deep technical details, consult the following child pages:
- [Test Suite Layout and Fixtures](#5.1) — Covers the `tests/` directory layout, `conftest.py` rules, offline execution guards, release-contract fixtures, and configuration validation tests.
- [Regression and Reporting Tests](#5.2) — Covers review regressions, grounding score evaluation modes, per-example sidecars, raw trace reporting, and inference retry semantics.
- [Perception Validation Harness and Demo Endpoint](#5.3) — Covers `validation/` scripts, sample reviews, `docs/validation.md`, the demo endpoint documentation, and the GitHub Actions CI workflow.

---

## 5.1. Test Suite Layout and Fixtures

The test infrastructure is partitioned into core unit tests under `tests/` and benchmark evaluation tests under `tests/evaluation/` [tests/README.md:1-8()]. The test suite is designed to execute entirely offline without requiring live GPUs, remote model servers, or external API keys [tests/README.md:15-18()]. This is enforced by `conftest.py`, which strips provider credentials and proxy variables from the environment and blocks non-loopback network connections [tests/README.md:15-18()].

Configuration validation is handled rigorously; every invalid mutation of an agent configuration yields a precise, actionable error message naming the offending option [tests/test_config_validation.py:1-3()]. Frozen reference outputs (`tests/fixtures/`) store captured research outputs (such as old release memory behaviors, capability responses, and protocol formats) to prevent regressions against published paper baselines [tests/fixtures/README.md:1-11()].

```mermaid
graph TD
    A["Test Execution Entrypoint"] --> B["conftest.py (Offline Guard)"]
    B --> C["tests/test_config_validation.py"]
    B --> D["tests/test_local_tools.py"]
    B --> E["tests/fixtures/ (Frozen Reference Outputs)"]
    C --> F["load_agent_config()"]
    D --> G["Zoom_In_Tool & interpret_camera_trajectory"]
    E --> H["memory_old_release.json & capabilities/"]

    sub5.1["For details, see Test Suite Layout and Fixtures (#5.1)"]
    style sub5.1 fill:none,stroke:none
```
*Diagram 1: Test Suite Layout and Fixture Architecture bridging test runners to configuration validation and reference files.*

Sources: `tests/README.md:1-18()`, `tests/test_config_validation.py:1-83()`, `tests/fixtures/README.md:1-22()`, `tests/test_local_tools.py:1-13()`

For details, see [Test Suite Layout and Fixtures](#5.1).

---

## 5.2. Regression and Reporting Tests

Regression tests monitor agent reasoning quality, grounding accuracy, tool failure recovery, and trace serialization consistency. Because `OpenVLHarness` supports complex multi-turn execution loops with multimodal memory updates, test suites validate that intermediate visual states (`input_image_N`, `tool_generated_image_N`) and VirtualCall records do not drift across updates.

Additionally, reporting utilities and per-example sidecars capture raw execution traces, facilitating post-hoc analysis of agent failures, retry behaviors, and API degradation metrics.

```mermaid
graph TD
    A["Evaluation Runner"] --> B["Per-Example Sidecars"]
    A --> C["Raw Trace Exporter"]
    B --> D["Grounding Score Modes"]
    C --> E["Inference Retry Behavior"]
    D --> F["Review Regression Check"]

    sub5.2["For details, see Regression and Reporting Tests (#5.2)"]
    style sub5.2 fill:none,stroke:none
```
*Diagram 2: Regression Testing and Reporting Flow associating runtime artifacts with validation metrics.*

Sources: `tests/README.md:1-8()`

For details, see [Regression and Reporting Tests](#5.2).

---

## 5.3. Perception Validation Harness and Demo Endpoint

Automated continuous integration is managed via GitHub Actions `.github/workflows/tests.yml`, which executes linting via `ruff` and runs pytest across a matrix of Python versions (`3.10`, `3.11`, `3.12`, `3.13`) using different optional dependency bundles (`test`, `test,server,eval`) [.github/workflows/tests.yml:1-49()]. 

Beyond core unit tests, the repository includes a perception validation harness (`validation/`), sample review documentation (`docs/validation.md`), and demonstration endpoint guides that verify GPU-backed perception services (such as SAM3, GroundingDINO, and OCR) against standardized visual queries.

```mermaid
graph TD
    A["GitHub Actions Workflow (.github/workflows/tests.yml)"] --> B["Lint Job (ruff check)"]
    A --> C["Test Matrix (Python 3.10-3.13)"]
    C --> D["Optional Extras (test, server, eval)"]
    C --> E["Perception Validation Harness (validation/)"]
    E --> F["Demo Endpoint Documentation (docs/validation.md)"]

    sub5.3["For details, see Perception Validation Harness and Demo Endpoint (#5.3)"]
    style sub5.3 fill:none,stroke:none
```
*Diagram 3: CI Pipeline and Validation Infrastructure mapping GitHub Actions workflows to code entity checks.*

Sources: `.github/workflows/tests.yml:1-49()`

For details, see [Perception Validation Harness and Demo Endpoint](#5.3).

---

# Page: Test Suite Layout and Fixtures

# Test Suite Layout and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/__init__.py](evaluation_kit/__init__.py)
- [examples/local_tools.yaml](examples/local_tools.yaml)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/evaluation/conftest.py](tests/evaluation/conftest.py)
- [tests/fixtures/README.md](tests/fixtures/README.md)
- [tests/fixtures/capabilities/old_release.json](tests/fixtures/capabilities/old_release.json)
- [tests/fixtures/model_protocol/auxiliary_old_release.json](tests/fixtures/model_protocol/auxiliary_old_release.json)
- [tests/fixtures/model_protocol/old_release.json](tests/fixtures/model_protocol/old_release.json)
- [tests/test_config_validation.py](tests/test_config_validation.py)
- [tests/test_eval_cli_minimal.py](tests/test_eval_cli_minimal.py)
- [tests/test_examples.py](tests/test_examples.py)
- [tests/test_local_tools.py](tests/test_local_tools.py)
- [tests/test_offline_guard.py](tests/test_offline_guard.py)
- [tests/test_services.py](tests/test_services.py)

</details>



## Purpose and Scope
This page covers the structure and implementation of the OpenVLHarness test suite located in `tests/`. The test infrastructure is designed to run entirely offline without GPUs, real model endpoints, or external API keys. It validates configuration correctness, agent bootstrap protocols, in-process router/client communication, local CPU-bound tool backends, and guarantees release-contract stability via frozen fixtures [tests/README.md:1-18]().

---

## 1. Test Suite Directory Layout (`tests/`)
The `tests/` directory is structured to isolate component tests from evaluation integration tests. Evaluation tests (`tests/evaluation/`) require optional dependency extra packages (`openpyxl`, `pandas`, `portalocker`, `sty`, `validators`, `xlsxwriter`) and are conditionally collected based on environment capability [tests/conftest.py:1-13]().

```
tests/
├── conftest.py                # Global test setup, offline guard, optional eval ignore
├── README.md                  # Test suite overview and command guide
├── test_config_validation.py  # Systematic config mutation and validation checks
├── test_eval_cli_minimal.py   # CLI behavior checks when eval extra is missing
├── test_examples.py           # Example YAML verification against README and schemas
├── test_local_tools.py        # Pure-CPU tool backend unit tests (zoom, camera trajectory)
├── test_offline_guard.py      # Verification of socket-level network isolation
├── test_services.py           # In-process FastAPI router and client contract tests
├── evaluation/
│   ├── conftest.py            # Deterministic scheduling fixtures for evaluation tests
│   └── ...                    # Benchmark runner, dataset, and judge tests
└── fixtures/
    ├── README.md              # Provenance description of frozen test fixtures
    ├── memory_old_release.json
    ├── capabilities/          # Service response fixtures and public tool schemas
    └── model_protocol/        # Request payload and adapter serialization fixtures
```

Sources: `tests/README.md:1-18](), [tests/conftest.py:1-14](), [tests/fixtures/README.md:1-21]()`

---

## 2. Conftest and Global Offline Guard (`tests/conftest.py`)
To prevent accidental egress to external model APIs, search providers, or cloud endpoints, `tests/conftest.py` implements an `autouse` pytest fixture named `offline` [tests/conftest.py:20-22](). 

### Implementation and Data Flow
When any test runs, the `offline` fixture executes the following steps:
1. **Credential Sanitization**: Purges all known LLM provider keys (`OPENAI_API_KEY`, `MOONSHOT_API_KEY`, etc.) and cloud storage credentials from `os.environ` [tests/conftest.py:15-16, 28-29]().
2. **Proxy Disabling**: Deletes HTTP/HTTPS proxy variables and enforces `NO_PROXY=*` to prevent proxy tunneling [tests/conftest.py:17, 30-31]().
3. **Socket Interception**: Patches `socket.socket.connect` to intercept all outbound TCP connections. Any attempt to connect to a non-loopback host (anything other than `127.0.0.1`, `::1`, or `localhost`) immediately raises an `OSError` [tests/conftest.py:32-40]().
4. **Conditional Collection**: Automatically ignores `tests/evaluation/*` glob patterns if optional evaluation packages are not installed in the active environment [tests/conftest.py:7-13]().

```mermaid
graph TD
  A["pytest test execution"] --> B["autouse fixture: offline(monkeypatch)"]
  B --> C["Clear CREDENTIALS and PROXIES"]
  B --> D["Set NO_PROXY=*"]
  B --> E["Monkeypatch socket.socket.connect"]
  E --> F{"Is target address loopback?"}
  F -- "Yes (127.0.0.1 / ::1 / localhost)" --> G["Allow standard connect()"]
  F -- "No (External IP / Domain)" --> H["Raise OSError: tests are offline"]

  sub5["tests/conftest.py"]
  sub6["tests/test_offline_guard.py"]
```
*Figure 1: Network isolation and offline guard data flow [tests/conftest.py:1-40]().*

Sources: `tests/conftest.py:1-41](), [tests/test_offline_guard.py:1-8]()`

---

## 3. Release-Contract Fixtures and Frozen References (`tests/fixtures/`)
The `tests/fixtures/` directory contains frozen reference outputs captured from the paper implementation [tests/fixtures/README.md:1-9](). These files serve as regression boundaries:
- **Synthetic Inputs**: All inputs consist of tiny generated PNGs, arrays, invented URLs, and nonfunctional keys [tests/fixtures/README.md:5-6]().
- **Provenance Tracking**: Each `*old_release.json` file contains a `provenance` metadata dictionary recording the source commit and file hashes from the private research codebase [tests/fixtures/README.md:7-9]().
- **Capability Schemas**: `tests/fixtures/capabilities/public_schemas.json` locks the public tool schemas across the nine model-facing capabilities [tests/fixtures/README.md:13-18]().

Sources: `tests/fixtures/README.md:1-22]()`

---

## 4. Configuration Validation and Example Tests (`tests/test_config_validation.py`, `tests/test_examples.py`)
Configuration validation is exhaustively tested by `tests/test_config_validation.py`, which subjects a valid configuration fixture to single-rule mutations and asserts that `load_agent_config` throws actionable error messages [tests/test_config_validation.py:1-82]().

### Configuration Mutation Matrix
The test suite systematically tests invalid schema definitions using parametrized mutations:
- **Missing Sections**: Dropping required configuration blocks like `services.tools.ocr` [tests/test_config_validation.py:57]().
- **Type Violations**: Passing strings where integers or booleans are expected (e.g., `max_iterations: 0` or `paired_sampling_seed: "yes"`) [tests/test_config_validation.py:39-41]().
- **Enum Bounds**: Invalid ports (`port: 70000`) or unsupported transport mechanisms (`transport: docker`) [tests/test_config_validation.py:56, 64]().
- **Environment Expansion**: Verifying missing environment variables trigger errors (`OPENVL_TEST_UNSET_VARIABLE`) [tests/test_config_validation.py:67-68]().

Additionally, `tests/test_examples.py` ensures that all YAML files under `examples/` (such as `examples/local_tools.yaml`) successfully build agent instances, initialize FastAPI routers, and match verbatim blocks inside `README.md` [tests/test_examples.py:1-45, examples/local_tools.yaml:1-41]().

```mermaid
graph TD
  A["test_config_validation.py"] --> B["load_agent_config(VALID_CONFIG)"]
  B --> C{"Apply mutation in CASES list"}
  C --> D["put / drop path"]
  D --> E["Call load_agent_config(mutated)"]
  E --> F{"Does it raise ValueError?"}
  F -- "Yes" --> G["Assert match against expected pattern"]
  F -- "No" --> H["Test Failure"]

  sub7["tests/test_config_validation.py"]
  sub8["openvlharness.bootstrap.load_agent_config"]
```
*Figure 2: Configuration validation error-path testing pipeline [tests/test_config_validation.py:12-82]().*

Sources: `tests/test_config_validation.py:1-82](), [tests/test_examples.py:1-44](), [examples/local_tools.yaml:1-40]()`

---

## 5. Service and Local Tool Contract Testing (`tests/test_services.py`, `tests/test_local_tools.py`)
The service layer and tool router contracts are verified using in-process FastAPI test clients without spinning up external network servers [tests/test_services.py:1-30]().

### Router Contract Testing (`tests/test_services.py`)
`RouterContractTests` validates client-server interactions over ASGI transport using `TestClient` and `ToolClient`:
- **Call ID and Timeout Preservation**: Verifies `tool_call_id`, timeouts, and concrete endpoint names survive HTTP serialization [tests/test_services.py:79-90]().
- **Error Propagation**: Tests that backend exceptions (like `ValueError` or `ToolArgumentError`) correctly propagate HTTP status codes `500` and `400` without triggering unintended retries [tests/test_services.py:92-123]().

### Local Tool Unit Testing (`tests/test_local_tools.py`)
Unit tests for CPU-bound backends cover:
- **Zoom Cropping**: Validates coordinate padding on the `0..1000` scale, image boundary clipping, and argument validation rejections via `ToolArgumentError` [tests/test_local_tools.py:25-34]().
- **Camera Trajectory Interpretation**: Tests camera motion delta calculations and rotation summaries expressed relative to the first camera frame [tests/test_local_tools.py:42-52]().

Sources: `tests/test_services.py:1-127](), [tests/test_local_tools.py:1-52]()`

---

# Page: Regression and Reporting Tests

# Regression and Reporting Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/evaluation/test_grounding_score_modes.py](tests/evaluation/test_grounding_score_modes.py)
- [tests/evaluation/test_inference_image_retry_failed.py](tests/evaluation/test_inference_image_retry_failed.py)
- [tests/evaluation/test_per_example_real_reporting.py](tests/evaluation/test_per_example_real_reporting.py)
- [tests/evaluation/test_per_example_sidecars.py](tests/evaluation/test_per_example_sidecars.py)
- [tests/evaluation/test_raw_trace_reporting.py](tests/evaluation/test_raw_trace_reporting.py)
- [tests/evaluation/test_reporting_utils_full_trajectory.py](tests/evaluation/test_reporting_utils_full_trajectory.py)
- [tests/evaluation/test_run_identity.py](tests/evaluation/test_run_identity.py)
- [tests/test_raw_trace.py](tests/test_raw_trace.py)
- [tests/test_review_regressions.py](tests/test_review_regressions.py)

</details>



## Purpose and Scope
This page details the regression and reporting validation suite for OpenVLHarness. It covers test mechanisms safeguarding against known vulnerabilities (such as coding execution timeouts, thread-safety leaks, and credential leakage), grounding score modes (`constant` vs. `original`), per-example file-based sidecar persistence replacing legacy pickles, raw trace reporting with tokenizer verification, and inference retry behavior for failed task recovery.

---

## 1. Review Regressions and Reliability Boundaries
The test suite validates critical security and concurrency boundaries discovered during independent release reviews [tests/test_review_regressions.py:1-21]. These tests ensure isolation between concurrent agent threads, safe handling of system signals, and strict input validation.

### Key Validation Mechanisms
- **Fractional Coding Timeouts**: Verifies that Python execution limits correctly utilize POSIX timers (`setitimer`), enforcing sub-second deadlines while properly restoring previous signal handlers and alarm states [tests/test_review_regressions.py:23-43].
- **Thread-Safe Stdout Isolation**: Ensures that parallel code execution sub-agents do not leak stdout streams or interfere with unrelated agent threads [tests/test_review_regressions.py:44-68].
- **Credential Sanitization**: Validates that endpoints containing userinfo credentials (e.g., `http://user:pass@host`) are rejected immediately by `ModelAdapter`, `ToolClient`, and configuration loading before establishing connections or generating log entries [tests/test_review_regressions.py:69-83].
- **Grounding Result Validation**: Confirms that malformed or out-of-bounds grounding responses from perception tools fail explicitly before contaminating memory stores or registering tool-generated images [tests/test_review_regressions.py:84-106].

```mermaid
graph TD
    A["IncomingToolRequest"] --> B{"Check URL Userinfo"}
    B -- "Contains Credentials" --> C["Raise ValueError"]
    B -- "Clean URL" --> D["Execute Python / Perception"]
    D --> E{"Check Timeout / Output"}
    E -- "Timeout Exceeded" --> F["CodeExecutionTimeoutError"]
    E -- "Malformed Boxes" --> G["Reject Without Memory Pollution"]
    E -- "Valid Result" --> H["Commit to MemoryStore"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: Reliability boundary enforcement flow for untrusted inputs and tool execution.*

Sources: `tests/test_review_regressions.py:1-110`

---

## 2. Grounding Score Modes
OpenVLHarness evaluation datasets (such as ODinW, FSCD, and LVIS) support distinct grounding score resolution modes via judge configurations and environment overrides (`SCORE_MODE`) [tests/evaluation/test_grounding_score_modes.py:1-58].

### Score Mode Mechanics
- **Resolution (`eval_bridge._resolve_score_modes`)**: Parses and normalizes score modes from environment variables or judge parameters, supporting `constant` (default uniform confidence) and `original` (retained confidence scores from detection sidecars) [tests/evaluation/test_grounding_score_modes.py:23-56].
- **Metric Adaptation**: Ensures that COCO and LVIS evaluation pipelines correctly write primary metrics and prediction scores reflecting the active mode [tests/evaluation/test_grounding_score_modes.py:70-118].

```mermaid
graph TD
    A["JudgeConfig / SCORE_MODE"] --> B["eval_bridge._resolve_score_modes"]
    B --> C{"Mode Type"}
    C -- "constant" --> D["Assign Unit Score (1.0)"]
    C -- "original" --> E["Extract Sidecar Detection Confidence"]
    D --> F["Persist Metrics & Predictions JSON"]
    E --> F

    classDef default stroke:#333,fill:#fff;
```
*Figure 2: Grounding score mode resolution and metric persistence.*

Sources: `tests/evaluation/test_grounding_score_modes.py:1-119`

---

## 3. Per-Example Sidecars and State Persistence
Evaluation runs utilize a robust file-based persistence layer instead of legacy monolithic pickles (`_supp.pkl`) [tests/evaluation/test_per_example_sidecars.py:57-84].

### Persistence Architecture
- **Per-Example Record Layout**: Each completed inference task writes independently to `results/<idx>.json` accompanied by a completion flag in `_done/<idx>.flag` [tests/evaluation/test_per_example_sidecars.py:57-84].
- **Artifact Directories**: Full conversation trajectories, HTML visualizers, and tool detection sidecars are exported to subdirectories (`full_trajectories/`, `htmls/`, `tool_detections/`, `raw_traces/`) [tests/evaluation/test_per_example_real_reporting.py:76-130].
- **Short-Circuiting and Resume**: Subsequent evaluation passes check for existing result files or completion flags, enabling safe interruption recovery without re-running finished tasks [tests/evaluation/test_per_example_sidecars.py:86-128].

```mermaid
graph TD
    A["Dataset Item Task"] --> B["Model Generation"]
    B --> C["file_db.commit_atomic"]
    C --> D["Write results/<idx>.json"]
    C --> E["Write _done/<idx>.flag"]
    C --> F["Write full_trajectories/<idx>.json"]
    C --> G["Write tool_detections/<idx>.json"]
    H["Second Run / Resume"] --> I{"Flag Exists?"}
    I -- "Yes" --> J["Short-Circuit / Skip"]
    I -- "No" --> B

    classDef default stroke:#333,fill:#fff;
```
*Figure 3: Atomic per-example sidecar commit and resume workflow.*

Sources: `tests/evaluation/test_per_example_sidecars.py:1-128`, `tests/evaluation/test_per_example_real_reporting.py:1-151`

---

## 4. Raw Trace Reporting and Tokenizer Binding
When raw trace exports are requested, OpenVLHarness captures detailed generation traces, including token IDs and prompt structures, validated against pinned model tokenizers [tests/evaluation/test_raw_trace_reporting.py:1-160, tests/test_raw_trace.py:1-148].

### Raw Trace Validation
- **Export Verification (`reporting_utils.write_raw_trace_jsons`)**: Exports message logs and relative image attachments while preserving exact byte representations [tests/evaluation/test_raw_trace_reporting.py:37-60].
- **Error Quarantine**: Malformed traces, missing token IDs, or dangling image references are quarantined inside `errors/<task_id>.json` with persistent error codes, preventing corruption of successful exports [tests/evaluation/test_raw_trace_reporting.py:62-82].
- **Tokenizer Pining**: `ModelAdapter` verifies that requested models support raw trace export and loads revision-pinned tokenizers via HuggingFace `transformers` without executing full context counting during standard inference flows [tests/test_raw_trace.py:100-139].
- **Run Identity Integration**: Config hashes correctly incorporate model profile parameters and prompt bundle contents while stripping sensitive API keys [tests/evaluation/test_run_identity.py:70-168].

Sources: `tests/evaluation/test_raw_trace_reporting.py:1-252`, `tests/test_raw_trace.py:1-252`, `tests/evaluation/test_run_identity.py:1-230`

---

## 5. Inference Retry Behavior
Inference job runners handle incomplete or failed runs using specialized flags that inspect final result files [tests/evaluation/test_inference_image_retry_failed.py:1-110].

### Retry Mechanics
- **Skip Default**: By default, existing final prediction files are preserved without re-evaluating completed rows [tests/evaluation/test_inference_image_retry_failed.py:76-90].
- **Ignore Failed (`ignore_failed=True`)**: When enabled, `runner.infer_image_job` scans result files for sentinel failure messages (`runner.FAIL_MSG`) and re-invokes the model strictly for those failed indices, merging updated predictions back into the dataset result artifact [tests/evaluation/test_inference_image_retry_failed.py:92-110].

Sources: `tests/evaluation/test_inference_image_retry_failed.py:1-110`

---

# Page: Perception Validation Harness and Demo Endpoint

# Perception Validation Harness and Demo Endpoint

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [docs/demo_endpoint.md](docs/demo_endpoint.md)
- [docs/validation.md](docs/validation.md)
- [tests/test_http.py](tests/test_http.py)
- [validation/README.md](validation/README.md)
- [validation/perception_samples.json](validation/perception_samples.json)
- [validation/review_summary.json](validation/review_summary.json)
- [validation/run_perception.py](validation/run_perception.py)

</details>



The purpose and scope of this page cover the validation infrastructure, regression testing scripts, frozen integration datasets, release documentation protocols, live demo endpoint specifications, and continuous integration workflows defined in `validation/`, `docs/`, and `.github/workflows/`.

---

## 1. Perception Validation Harness (`validation/`)

The perception validation harness provides an automated pipeline to verify integration correctness across frozen subsets of perception benchmarks (`ODinW` and `FSC147`) without running the full 22-benchmark evaluation kit [validation/run_perception.py:1-3, validation/README.md:1-6](). 

The script `validation/run_perception.py` reads a frozen JSON manifest (`validation/perception_samples.json`), validates SHA-256 hashes of sample images and questions, and executes direct-metric evaluation via `evaluation_kit` [validation/run_perception.py:13-31, 37-48]().

### Data Flow and Verification Logic

```mermaid
graph TD
    A["CLIArguments --manifest --data-root"] --> B["main() validation/run_perception.py:34-81"]
    B --> C["selected_datasets() validation/run_perception.py:13-31"]
    C --> D["build_dataset() evaluation_kit/dataset.py"]
    C --> E["HashVerification sha256validation validation/run_perception.py:24-28"]
    E --> F["CheckOnlyCheck --check-only validation/run_perception.py:49-51"]
    B --> G["AgentInitialization build_agent() openvlharness/bootstrap.py"]
    G --> H["RunManifestCreation build_run_manifest() evaluation_kit/utils/run_identity.py"]
    H --> I["InferenceJobExecution infer_image_job() evaluation_kit/__init__.py"]
    I --> J["EvaluationScoring dataset.evaluate()"]
```
*Sources: [validation/run_perception.py:1-81](), [validation/perception_samples.json:1-8]()*

### Key Functions and Modules

- `selected_datasets(manifest, data_root)`: Iterates through dataset specifications in the manifest, builds datasets using `evaluation_kit.dataset.build_dataset`, indexes them by sample ID, and asserts that image binary data and question strings match their frozen SHA-256 hashes [validation/run_perception.py:13-31]().
- `main()`: Parses command-line arguments (`--manifest`, `--data-root`, `--config`, `--output-dir`, `--check-only`), establishes environment overrides (`LMUData`, `GLIP_ROOT`, `FULL_TRAJECTORIES_LIMIT`), writes out a run manifest (`run_manifest.json`), and dispatches image inference jobs [validation/run_perception.py:34-77]().

| Argument / Env Var | Default | Description |
| --- | --- | --- |
| `--manifest` | `perception_samples.json` | Frozen sample selection JSON file path [validation/run_perception.py:37](). |
| `--data-root` | Required | Local path to prepared `LMUData` dataset repository [validation/run_perception.py:39](). |
| `--config` | `configs/agent/qwen3_8b_paper.yaml` | Agent system YAML configuration for live runs [validation/run_perception.py:40](). |
| `--output-dir` | None | Target run directory; required for live execution (prevents overwriting) [validation/run_perception.py:41, 52-55](). |
| `--check-only` | `False` | Verifies data and hashes without initializing models or tool clients [validation/run_perception.py:42](). |
| `FULL_TRAJECTORIES_LIMIT` | `-1` | Environmental override forcing complete trajectory exports [validation/run_perception.py:46](). |

Sources: [validation/run_perception.py:1-81](), [validation/README.md:1-60]()

---

## 2. Release Validation and Metrics Audit (`docs/validation.md`)

Release validation ensures behavioral consistency across source extractions, dependency updates, and platform migrations. The test framework tracks offline test suites, deterministic trajectory replays, and live backbone execution metrics [docs/validation.md:1-53]().

### Summary Audit Statistics

The test suite and validation harness measure performance across multiple dimensions, tracked in `validation/review_summary.json` [validation/review_summary.json:1-115]():

| Category | Metric Name | Recorded Value | Notes |
| --- | --- | --- | --- |
| **Offline Suite** | Passed Tests / Subtests | 246 / 351 | Zero skips; 14 inherited deprecation warnings [validation/review_summary.json:4-9](). |
| **Replay Suite** | Evaluated Rows / Boundaries | 60 / 1,452 | 60/60 predictions unchanged with 0 request/exception errors [validation/review_summary.json:10-16](). |
| **Qwen3-VL-8B** | ODinW AP / FSC MAE / RMSE | 66.99 / 16.00 / 31.27 | 25 dataset cases, 1 recovered execution error [validation/review_summary.json:35-49](). |
| **GPT-6-Luna** | ODinW AP / FSC MAE / RMSE | 78.12 / 13.33 / 30.20 | 25 dataset cases, 1 recovered execution error [validation/review_summary.json:50-64](). |

Sources: [docs/validation.md:1-126](), [validation/review_summary.json:1-115]()

---

## 3. Live Demo Endpoint and External Model Hosting (`docs/demo_endpoint.md`)

The interactive demo (`https://huggingface.co/spaces/uclanlp/OpenVLHarness`) executes the agent loop and perception tools on server infrastructure while allowing users to supply their own vision-language model via an OpenAI-compatible endpoint [docs/demo_endpoint.md:1-7]().

### Endpoint Requirements and Specifications

```mermaid
graph TD
    A["DemoClient HuggingFaceSpace"] --> B["PublicHTTPSReverseProxy CloudflareTunnel"]
    B --> C["OpenAICompatibleServer vLLM/SGLang"]
    C --> D["ChatCompletionsEndpoint /v1/chat/completions"]
    C --> E["ModelRegistry Qwen3VL-8B-Instruct"]
    D --> F["NativeToolCallingParser hermes_parser"]
    D --> G["VisionLanguageModelInput image_support"]
```
*Sources: [docs/demo_endpoint.md:1-27]()*

### Hosting Configuration Quick-Start (vLLM + Cloudflare)

To expose a locally hosted model for the demo endpoint, deploy the model with native tool-calling parsers and establish a public secure tunnel [docs/demo_endpoint.md:28-68]():

1. **Serve the Model**: Run `vllm serve` with auto-tool-choice enabled and an explicit API key [docs/demo_endpoint.md:33-46]():
   ```bash
   vllm serve Qwen/Qwen3-VL-8B-Instruct \
     --served-model-name Qwen/Qwen3-VL-8B-Instruct \
     --host 127.0.0.1 --port 8000 --api-key "$VLLM_KEY" \
     --max-model-len 32768 --gpu-memory-utilization 0.90 \
     --enable-auto-tool-choice --tool-call-parser hermes \
     --limit-mm-per-prompt '{"video": 0}'
   ```
2. **Expose via Tunnel**: Create a secure public tunnel using `cloudflared` [docs/demo_endpoint.md:60-68]():
   ```bash
   cloudflared tunnel --url http://127.0.0.1:8000
   ```
3. **Configure Demo Fields**: Input the generated `https://.../v1` Base URL, exact model ID string, and bearer API key into the demo UI [docs/demo_endpoint.md:79-88]().

Sources: [docs/demo_endpoint.md:1-114]()

---

## 4. Continuous Integration Workflow (`.github/workflows/tests.yml`)

Automated quality control is enforced via GitHub Actions (`.github/workflows/tests.yml`), ensuring syntax correctness and test suite reliability across multiple Python runtimes [processing .github/workflows/tests.yml:1-49]().

### CI Jobs and Matrix Strategy

The workflow defines two concurrent jobs: `lint` and `test` [.github/workflows/tests.yml:16-37]():

- **Lint Job**: Runs on `ubuntu-latest` using Python 3.12, executing `ruff check` with isolated rule selections (`E9`, `F63`, `F7`, `F82`) for syntax errors and undefined names [.github/workflows/tests.yml:17-28]().
- **Test Job**: Executes a matrix strategy across Python versions `3.10`, `3.11`, `3.12`, and `3.13` with dependency extras `["test"]` and `["test,server,eval"]` [.github/workflows/tests.yml:29-37](). It installs the package in editable mode with pip caching enabled, and runs `pytest` with duration tracking [.github/workflows/tests.yml:38-48]().

Sources: [.github/workflows/tests.yml:1-48]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/models.md](docs/models.md)
- [docs/runtime.md](docs/runtime.md)
- [evaluation_kit/dataset/README.md](evaluation_kit/dataset/README.md)
- [evaluation_kit/dataset/image_shortqa.py](evaluation_kit/dataset/image_shortqa.py)
- [evaluation_kit/dataset/simplevqa.py](evaluation_kit/dataset/simplevqa.py)
- [openvlharness/bootstrap.py](openvlharness/bootstrap.py)
- [openvlharness/services/degradation.py](openvlharness/services/degradation.py)
- [openvlharness/services/model_registry.yaml](openvlharness/services/model_registry.yaml)
- [openvlharness/services/models.py](openvlharness/services/models.py)
- [openvlharness/services/server.py](openvlharness/services/server.py)
- [openvlharness/services/tools/python_coding_agent/tool.py](openvlharness/services/tools/python_coding_agent/tool.py)
- [tests/evaluation/test_judge_precheck.py](tests/evaluation/test_judge_precheck.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_security_boundaries.py](tests/test_security_boundaries.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural abstractions, evaluation protocols, and service components used throughout OpenVLHarness. Each term references its primary implementation files and classes to assist developers and researchers navigating the repository.

Sources: [`README.md:1-60](), [`docs/runtime.md:1-32]()

---

## Core Agent and Runtime Terms

### MainAgent
The central agent implementation (`MainAgent`) that owns the turn-ordering loop, one-call enforcement per turn, stopping conditions, and final reporting. It coordinates between the model adapter, the multimodal memory store, and the capability layer.
- **Code Pointer:** [`docs/runtime.md:3-19]()

### VirtualCall
A record representing a single native tool invocation containing the model's call ID, selected tool name, and arguments. It tracks success/error states, canonical data, model-facing evidence, and artifact references.
- **Code Pointer:** [`docs/runtime.md:25-30]()

### Environment Update
A structured textual block appended to the conversation history after tool execution. It lists newly registered images, data bindings, and webpages in a fixed order following a preamble, implementing either an `always` or `on_change` context policy.
- **Code Pointer:** [`docs/runtime.md:38-69]()

### Capability vs. Tool
- **Capability:** A public, task-level interface (e.g., visual grounding, OCR, depth estimation) that defines input schemas, translation logic, and how raw tool outputs are rendered into human- and model-readable evidence.
- **Tool:** The concrete execution backend implementing the capability (e.g., `SAM3`, `PaddleOCR-VL`, `Depth Anything 3`).
- **Code Pointer:** [`docs/runtime.md:20-24](), [`openvlharness/bootstrap.py:16-22]()

### Context Policy
Rules governing how context windows, token budgets, and historical state are managed. It enforces maximum input/output constraints, such as ensuring `agent.max_context_length` exceeds the orchestrator's effective token budget plus a margin.
- **Code Pointer:** [`docs/models.md:65-76]()

### Prompt Bundle
A packaged set of system prompts, user message prefixes, and formatting templates defined within model profiles or runner modules (e.g., Qwen's `v8_instruct` prompt).
- **Code Pointer:** [`docs/runtime.md:72-78](), [`docs/models.md:1-12]()

---

### Diagram: Runtime Bootstrap and Agent Execution Mapping
```mermaid
flowchart TD
    subcode["Natural Language Space"]
        N1["Agent Bootstrap Configuration"]
        N2["Agent Loop & Turn Ordering"]
        N3["Model Service Interaction"]
    end
    subcode["Code Entity Space"]
        C1["load_agent_config in bootstrap.py"]
        C2["MainAgent iteration loop"]
        C3["ModelAdapter and AuxiliaryModel in models.py"]
    end
    N1 --> C1
    N2 --> C2
    N3 --> C3
    C1 --> C2
    C2 --> C3
```
Sources: [`docs/runtime.md:3-19](), [`openvlharness/bootstrap.py:63-90](), [`openvlharness/services/models.py:75-145]()

---

## Services and Infrastructure Terms

### Backend Group
Logical categorization of concrete execution backends used for rate-limiting, concurrency control, and semaphore allocation inside the FastAPI tool router.
- **Code Pointer:** [`openvlharness/services/server.py:22-30]()

### Degradation Counter
Process-local, monotonic metrics tracking silent fallbacks where a tool succeeds despite a dependent component failure (e.g., summarizer timing out, falling back to raw search results). Exposed via `/backend-status`.
- **Code Pointer:** [`openvlharness/services/degradation.py:1-43]()

### Raw Trace
An optional diagnostic export mode (`--save-raw-trace`) supported exclusively by the `qwen3-vl-8b-instruct` profile. It records token IDs (`prompt_token_ids` and response tokens) to reconstruct ChatML trajectories and exact image alignments.
- **Code Pointer:** [`docs/models.md:78-114]()

### Serper Lens
A multimodal reverse image search capability utilizing Serper combined with Qwen auxiliary reasoning to find visual matches and perform multimodal reranking.
- **Code Pointer:** [`README.md:87-93]()

### Image Host
A FastAPI-backed service component or provider (`upload_image_bytes`) responsible for hosting intermediate images, content-hash deduplication, and validating public URL reachability.
- **Code Pointer:** [`README.md:115-136]()

---

### Diagram: Tool Execution and Service Routing Mapping
```mermaid
flowchart TD
    subcode["Natural Language Space"]
        N4["Tool Router Application"]
        N5["Backend Concurrency Control"]
        N6["Silent Component Degradation"]
    end
    subcode["Code Entity Space"]
        C4["create_app in server.py"]
        C5["BACKEND_GROUPS and semaphores in server.py"]
        C6["record and snapshot in degradation.py"]
    end
    N4 --> C4
    N5 --> C5
    N6 --> C6
    C4 --> C5
    C5 --> C6
```
Sources: [`openvlharness/services/server.py:22-130](), [`openvlharness/services/degradation.py:1-43]()

---

## Evaluation Kit and Judge Terms

### LMUData
The environment variable pointing to the root directory containing evaluation benchmark TSVs and dataset assets (e.g., images and annotations).
- **Code Pointer:** [`evaluation_kit/dataset/README.md:3-7]()

### Judge Protocols
Standardized evaluation strategies used by LLM judges to score model predictions:
- **`HLE`:** Binary judge utilizing a shared HLE prompt and JSON extraction parser.
- **`Judge_RS`:** Two-role auxiliary evaluation prompt parser.
- **`Judge_VDR`:** Contains-based plain-text judge used as the default for benchmark evaluation splits.
- **Code Pointer:** [`evaluation_kit/dataset/image_shortqa.py:58-143]()

### `REQUIRES_LLM_JUDGE`
A dataset class attribute and pre-check flag (`cli._check_judge`) ensuring that benchmarks requiring LLM evaluation fail before inference if no valid judge configuration is provided.
- **Code Pointer:** [`tests/evaluation/test_judge_precheck.py:33-40]()

### Run Manifest
Saved metadata records containing resolved profiles for every configured model service (including auxiliaries), SHA-256 hashes of bundled system prompts, and shared user prefixes used for resume identification.
- **Code Pointer:** [`docs/runtime.md:101-111]()

### Kept Indices
Configured limits on the number of search or retrieval results retained in memory or context per turn (e.g., `keep_k: 3` for text search) to prevent context window saturation.
- **Code Pointer:** [`openvlharness/services/server.py:146-152]()

Sources: [`evaluation_kit/dataset/README.md:1-10](), [`evaluation_kit/dataset/image_shortqa.py:50-145](), [`tests/evaluation/test_judge_precheck.py:30-40]()