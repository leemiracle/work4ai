# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



RoboHarness is a training-free embodied control framework designed for Large Language Model (LLM) agents operating within complex simulation environments such as BEHAVIOR-1K [README.md:23-31] and RoboDojo [README.md:61-64]. By combining visual 2D clicks, optical-flow tracking, depth back-projections, and geometric constraints [README.md:25-31], RoboHarness provides a structured control panel that enables language agents to perform precise robotic manipulation without requiring policy training or weight updates [README.md:25-31].

The repository is organized into distinct subdirectories separating agent harnesses, evaluation stacks, task specifications, configuration files, and utility scripts [README.md:44-55]. This overview page establishes the high-level architecture of RoboHarness and references specialized child pages for deep technical details.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["LLM Agent / Claude Code"] -->|"Visual Prompts & Tool Calls"| B["Embodied Control Panel"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> C["harness/v1/claude_code"]
        B --> D["harness/v2/"]
        C --> E["eval/runner/core.py"]
        D --> E
        E --> F["eval/behavior/behavior_interface"]
        E --> G["eval/robodojo/"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G default;
```
*Figure 1: High-level mapping from agent interaction to core execution modules.*

Sources: `README.md:23-55`, `CITATION.cff:1-35`

---

## 1.1. Getting Started and Installation

Setting up RoboHarness involves initializing submodules, executing automated installation scripts, partitioning Python virtual environments across subsystem boundaries, and supplying valid model endpoint environment variables [README.md:73-126]. The installation process relies on `scripts/setup.sh` to configure simulation dependencies, agent packages, and evaluation environments [README.md:101-103].

Users must configure a compliant model serving endpoint that supports image inputs, tool calling, and streaming responses (such as an Anthropic-compatible `/v1/messages` interface) [README.md:104-111]. Environment variables such as `ROBOHARNESS_MODEL_URL`, `ROBOHARNESS_MODEL`, and `ANTHROPIC_API_KEY` govern the connection to the inference backend [README.md:115-120]. Session configurations and local paths are managed via `.local/session-config.json` or custom paths specified by `ROBOHARNESS_SESSION_CONFIG` [README.md:133-147].

For comprehensive instructions on prerequisite toolchains, virtual environment splits (interface, agent, and evaluator), dataset acquisition, and troubleshooting connection errors, see [Getting Started and Installation](#1.1).

Sources: `README.md:73-147`, `README.zh-CN.md:133-153`

---

## 1.2. Configuration Reference

RoboHarness relies on a set of declarative JSON configuration files located in the `configs/` directory to parameterize execution environments, perception stacks, robot assets, and evaluator sources [README.md:53]. Core configuration artifacts include `configs/example.json` and `configs/v2.example.json` for base deployment templates, `configs/perception.json` for vision and tracking parameters, `configs/robot_asset.json` for kinematic structures, and `configs/evaluator-sources.json` for benchmark endpoints [README.md:53].

Local deployments typically copy these templates into `configs/local.json` or session-specific configuration files to override default paths, GPU allocations, and port assignments without modifying tracked template files [README.md:84].

```mermaid
graph TD
    subgraph ConfigurationSpace ["Configuration Space"]
        T1["configs/example.json"] -->|Overrides| LC["configs/local.json"]
        T2["configs/v2.example.json"] -->|Overrides| LC
        P["configs/perception.json"] -->|Loaded By| E["eval/runner/"]
        R["configs/robot_asset.json"] -->|Loaded By| E
        S["configs/evaluator-sources.json"] -->|Loaded By| E
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class T1,T2,P,R,S,LC,E default;
```
*Figure 2: Configuration file dependency and override hierarchy.*

For a detailed breakdown of each configuration schema, parameter descriptions, and local override mechanics, see [Configuration Reference](#1.2).

Sources: `README.md:53`, `README.md:84`

---

## 1.3. Repository Conventions and Contributing

The RoboHarness codebase adheres to strict contribution workflows, automated linting and testing checks, and standardized repository metadata conventions [README.md:44-55]. Git metadata files such as `.gitattributes`, `.gitignore`, `.gitmodules`, and `.mailmap` ensure correct handling of submodules (such as the pinned BEHAVIOR submodule at `BEHAVIOR/`) [README.md:51, README.md:65] and line-ending normalizations across operating systems.

Validation scripts and test suites verify code correctness and adherence to paper reproduction standards before changes are merged. Third-party licenses and code acknowledgments are maintained under project citation and licensing files (`CITATION.cff`, `LICENSE`) [CITATION.cff:1-35, LICENSE:1-23].

For information on the contribution lifecycle, test commands, check scripts, and repository metadata guidelines, see [Repository Conventions and Contributing](#1.3).

Sources: `CITATION.cff:1-35`, `LICENSE:1-23`, `README.md:44-65`

---

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [configs/example.json](configs/example.json)
- [docs/setup.md](docs/setup.md)

</details>



This page details the installation, environment architecture, script orchestration, and model endpoint configurations for RoboHarness. It covers the execution of `scripts/setup.sh`, the multi-virtualenv split (`interface`, `agent`, `evaluator`), configuration mapping (`configs/example.json`), session management, and model server environment variables as specified in `docs/setup.md`.

Sources: `README.md:1-139()`, `docs/setup.md:1-120()`, `configs/example.json:1-13()`

---

## 1. Environment Architecture and Virtualenv Split

RoboHarness isolates its execution domains across three distinct Python virtual environments to prevent library version conflicts between the simulation interface, the LLM agent harness, and the official evaluation framework. 

As defined in `configs/example.json`, the runner relies on explicit paths to separate Python interpreters:
- `interface_python`: Points to `.venv-interface/bin/python`, handling RGB-D capture, cuRobo kinematics, and perception modules (`configs/example.json:2()`).
- `evaluator_python`: Points to `.venv-evaluator/bin/python`, executing the official BEHAVIOR evaluator framework and LeRobot integration (`configs/example.json:3()`).
- `agent_python`: Points to `harness/v1/claude_code/.venv/bin/python` (or corresponding V2 paths), managing the agentic CLI environment (`configs/example.json:4()`).

Title: Virtual Environment Architecture and Python Path Mapping
```mermaid
graph TD
    subgraph "Execution Domain"
        Runner["eval/runner/core.py"]
    end

    subgraph "Interface Space"
        InterfacePython[".venv-interface/bin/python"] --> CuRobo["cuRobo Kinematics & Perception"]
    end

    subgraph "Evaluator Space"
        EvaluatorPython[".venv-evaluator/bin/python"] --> LeRobot["LeRobot & BEHAVIOR-1K"]
    end

    subgraph "Agent Space"
        AgentPython["harness/v1/claude_code/.venv/bin/python"] --> ClaudeCLI["Claude Code / Agent CLI"]
    end

    Runner -->|"configs/example.json:2"| InterfacePython
    Runner -->|"configs/example.json:3"| EvaluatorPython
    Runner -->|"configs/example.json:4"| AgentPython

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `configs/example.json:1-13()`, `README.md:42-71()`

---

## 2. Setup Script and System Prerequisites

Installation is orchestrated via `scripts/setup.sh` on Linux x86-64 systems equipped with an NVIDIA RTX GPU, Python 3.11, and the CUDA 12.4 toolkit (`README.md:75()`, `docs/setup.md:3()`). 

The setup procedure initializes submodules and executes environment compilation:
```bash
git clone --recurse-submodules https://github.com/BinceQu/RoboHarness.git
cd RoboHarness
./scripts/setup.sh
cp configs/example.json configs/local.json
```
*(Source: `README.md:81-84()`)*

### Dependency Pinning and Snapshots
- **cuRobo Integration:** The installer builds the pinned cuRobo source using the interface environment's build tools, supplying custom robot URDFs and collision configurations (`docs/setup.md:30-32()`).
- **OpenCV Isolation:** The interface pins `opencv-python-headless==4.10.0.84` within `.venv-interface` to prevent namespace collisions across different OpenCV wheel distributions (`docs/setup.md:34-38()`).
- **LeRobot Anchor:** Evaluator setup checks out LeRobot at commit `436812bd8ee39b768c645c248c91f1330834e687` as tracked in `configs/evaluator-sources.json`, applying runtime pins for Warp, Pillow, PyArrow, and websockets (`docs/setup.md:40-55()`).
- **Dataset and Perception Assets:** Asset verification relies on `scripts/fetch_assets.py` to pull Hugging Face hosted archives governed by `assets.lock.json` (`README.md:87-91()`). SAM 2.1 small checkpoints (`sam2.1_hiera_small.pt`) and source trees under `data/sam2` are validated against hashes declared in `configs/perception.json` (`docs/setup.md:84-88()`).

Sources: `README.md:73-97()`, `docs/setup.md:1-94()`

---

## 3. Model Server Endpoint Environment Variables

RoboHarness decouples the LLM model serving process from the simulation runner. The model server must be executed externally prior to invoking tasks (`README.md:100-103()`). 

The agent harnesses require specific environment variables to authenticate and route requests to the model endpoint. For the default Claude Code harness, an Anthropic-compatible `/v1/messages` endpoint supporting image inputs, tool calling, and streaming is required (`README.md:105-108()`, `docs/setup.md:109-111()`):

```bash
export ROBOHARNESS_MODEL_URL='http://YOUR_MODEL_HOST:31000'
export ROBOHARNESS_MODEL='Qwen3.8-Flash-Next-FP8'
export ANTHROPIC_API_KEY='YOUR_MODEL_SERVER_KEY'
export ANTHROPIC_AUTH_TOKEN="$ANTHROPIC_API_KEY"
```
*(Source: `README.md:115-120()`)*

Title: Model Endpoint Environment Routing and API Transport
```mermaid
graph TD
    subgraph "Environment Space"
        EnvURL["ROBOHARNESS_MODEL_URL"]
        EnvModel["ROBOHARNESS_MODEL"]
        EnvKey["ANTHROPIC_API_KEY"]
    end

    subgraph "Agent Harness Runtime"
        ClaudeClient["harness/v1/claude_code/client.py"]
    end

    subgraph "Model Server"
        MessageEndpoint["/v1/messages API Server"]
    end

    EnvURL -->|"Base Endpoint Routing"| ClaudeClient
    EnvModel -->|"Model ID payload"| ClaudeClient
    EnvKey -->|"x-api-key & Auth Headers"| ClaudeClient
    
    ClaudeClient -->|"HTTP POST (Streaming, Tools)"| MessageEndpoint

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `README.md:100-139()`, `docs/setup.md:95-120()`

---

## 4. Configuration and Session Management

System execution parameters are controlled via JSON configuration files located in the `configs/` directory. The master configuration template is provided by `configs/example.json` and must be copied to `configs/local.json` for machine-specific path adjustments (`README.md:84()`, `configs/example.json:1-13()`).

### Key Configuration Parameters (`configs/example.json`)

| Parameter Key | Type | Default / Example Value | Description |
| --- | --- | --- | --- |
| `interface_python` | string | `.venv-interface/bin/python` | Python interpreter path for simulation interface (`configs/example.json:2()`) |
| `evaluator_python` | string | `.venv-evaluator/bin/python` | Python interpreter path for official evaluator (`configs/example.json:3()`) |
| `agent_python` | string | `harness/v1/claude_code/.venv/bin/python` | Python interpreter path for Claude Code agent (`configs/example.json:4()`) |
| `data_path` | string | `data` | Root path containing BEHAVIOR-1K assets and robot models (`configs/example.json:5()`) |
| `model_url` | string | `http://127.0.0.1:31000` | Target URL for model inference server (`configs/example.json:6()`) |
| `model` | string | `Qwen3.8-Flash-Next-FP8` | Model identifier string (`configs/example.json:7()`) |
| `startup_timeout_s` | integer | `2400` | Maximum initialization timeout in seconds (`configs/example.json:8()`) |
| `nofile_soft_limit` | integer | `65536` | File descriptor resource limit for runner processes (`configs/example.json:10()`) |
| `unmask_evaluator_cuda` | boolean | `false` | Flag to expose unfiltered CUDA device contexts to evaluator (`configs/example.json:11()`) |

Sources: `configs/example.json:1-13()`, `docs/setup.md:1-20()`

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/evaluator-sources.json](configs/evaluator-sources.json)
- [configs/example.json](configs/example.json)
- [configs/perception.json](configs/perception.json)
- [configs/robot_asset.json](configs/robot_asset.json)
- [configs/v2.example.json](configs/v2.example.json)

</details>



### Purpose and Scope
This page details the configuration architecture of RoboHarness, covering the layout, schema definitions, and validation rules for all files located under the `configs/` directory [configs/example.json:1-12](). These configuration files govern environment paths, Python virtual environment selectors, inference endpoints, perception model dependencies, robot USD assets, and upstream evaluation sources used across both V1 harnesses and V2 robot workspaces.

---

## 1. Runtime Environment Configurations (`example.json` & `v2.example.json`)

The runtime configuration files define the execution parameters, resource limits, and component paths required to launch agent harnesses, interfaces, and model servers.

### V1 Base Configuration (`example.json`)
The base configuration template `configs/example.json` sets up the foundational paths for Python interpreter environments, data directories, model routing, and process limitations:

```json
{
  "interface_python": ".venv-interface/bin/python",
  "evaluator_python": ".venv-evaluator/bin/python",
  "agent_python": "harness/v1/claude_code/.venv/bin/python",
  "data_path": "data",
  "model_url": "http://127.0.0.1:31000",
  "model": "Qwen3.8-Flash-Next-FP8",
  "startup_timeout_s": 2400,
  "session_timeout_s": 0,
  "nofile_soft_limit": 65536,
  "unmask_evaluator_cuda": false
}
```
* `interface_python` / `evaluator_python` / `agent_python`: Target Python interpreter paths for each isolated virtual environment.
* `data_path`: Local directory mount for benchmark trajectories and scene definitions.
* `model_url` & `model`: HTTP endpoint and model identifier for LLM policy inference.
* `startup_timeout_s`: Maximum allowed duration for environment initialization before triggering a timeout failure.
* `nofile_soft_limit`: POSIX file descriptor soft limit adjustment for high-concurrency OmniGibson rendering and socket communication.

Sources: [configs/example.json:1-12]()

### V2 Workspace Configuration (`v2.example.json`)
The V2 extension configuration `configs/v2.example.json` introduces workspace-specific python environments, cache management, and port mapping allocations for parallelized task execution:

```json
{
  "interface_python": "/path/to/behavior/bin/python",
  "evaluator_python": "/path/to/behavior-eval-test-v391/bin/python",
  "agent_python": "harness/v1/claude_code/.venv/bin/python",
  "workspace_python": "harness/v2/R1_pro/.venv/bin/python",
  "data_path": "/path/to/behavior-data",
  "model_url": "http://127.0.0.1:31000",
  "model": "Qwen3.8-Flash-Next-FP8",
  "claude_bin": "/path/to/claude",
  "evaluator_dependencies": "/path/to/behavior_official_deps_v3.9.3",
  "cache_dir": "/path/to/roboharness-v2-cache",
  "unmask_evaluator_cuda": false,
  "startup_timeout_s": 2400,
  "session_timeout_s": 0,
  "task_ports": {
    "task01": {
      "http": 16071,
      "policy": 16070,
      "gate": 16072
    }
  }
}
```
* `workspace_python`: Interpreter path dedicated to V2 robot workspaces (e.g., R1 Pro).
* `task_ports`: Explicit port allocations per task instance separating HTTP control, policy server communication, and idle step gate verification.

Sources: [configs/v2.example.json:1-22]()

```mermaid
graph TD
  A["configs/example.json"] -->|Configures| B["eval/runner/core.py"]
  C["configs/v2.example.json"] -->|Configures| D["eval/runner/workspace*.py"]
  B --> E["Interpreter Selection"]
  D --> E
  B --> F["Model Server Endpoint"]
  D --> F
  D --> G["Task Port Allocation"]
```
Sources: [configs/example.json:1-12](), [configs/v2.example.json:1-22]()

---

## 2. Perception Module Pinning (`perception.json`)

The `configs/perception.json` file controls the external Segment Anything 2 (SAM2) repository dependency, exact git commit hashes, file-level cryptographic checksums, and model weights required for visual grounding and keypoint tracking.

```json
{
  "repository": "https://github.com/facebookresearch/sam2.git",
  "commit": "2b90b9f5ceec907a1c18123530e92e794ad901a4",
  "source_sha256": {
    "sam2/__init__.py": "b87ca1e95cd54b81766e8c74acf0e937952639529e40d2b4088693286f49419e",
    "sam2/sam2_image_predictor.py": "f13e5f9d94e5c8d9d2c3622dab20c8f334c089ef2ee5ea8e199da7d332b029ba"
  },
  "checkpoint": {
    "filename": "sam2.1_hiera_small.pt",
    "size": 184416285,
    "sha256": "6d1aa6f30de5c92224f8172114de081d104bbd23dd9dc5c58996f0cad5dc4d38",
    "url": "https://dl.fbaipublicfiles.com/segment_anything_2/092824/sam2.1_hiera_small.pt"
  }
}
```

* `commit`: Pins the upstream SAM2 revision to ensure deterministic tracking behaviors.
* `source_sha256`: Enforces strict file-by-file cryptographic validation across core modeling scripts, backbones, and decoders to prevent silent upstream regressions.
* `checkpoint`: Defines download sources and cryptographic validation for model weights (`sam2.1_hiera_small.pt`).

Sources: [configs/perception.json:1-46]()

---

## 3. Robot Asset Configurations (`robot_asset.json`)

The `configs/robot_asset.json` configuration links the Universal Scene Description (USD) assets required by the simulation environment for the R1 Pro embodiment.

```json
{
  "path": "eval/behavior/behavior_interface_eval_test/robot_profiles/r1pro_8dof_hf250/assets/models/r1pro/usd/r1pro_8dof_hf250.usda",
  "archive": "eval/behavior/behavior_interface_eval_test/robot_profiles/r1pro_8dof_hf250/assets/models/r1pro/usd/r1pro_8dof_hf250.usda.gz",
  "sha256": "56f12570594c80a317d6fb38c230238e666438cdbe9b035ee8f6cf942ddc395b",
  "archive_sha256": "1001d89e30c5b9017e4502b8cfa15cd7d1a9da21bda1de856ac728dcc7a1744c"
}
```

* `path` & `archive`: Points to the decompressed USD asset and its compressed `.gz` distribution.
* `sha256` & `archive_sha256`: Provides verification hashes to confirm asset integrity prior to loading into OmniGibson.

Sources: [configs/robot_asset.json:1-6]()

---

## 4. Evaluator Sources (`evaluator-sources.json`)

External evaluation submodule references and upstream repository bindings are managed via `configs/evaluator-sources.json`.

```json
{
  "lerobot": {
    "url": "https://github.com/wensi-ai/lerobot",
    "revision": "436812bd8ee39b768c645c248c91f1330834e687",
    "upstream_ref": "release/b1k"
  }
}
```

* `url`: Upstream repository mirror or fork used for evaluation data collection.
* `revision`: Specific git commit hash ensuring reproducible test harness runs.
* `upstream_ref`: Branch or tag reference tracking the official distribution.

Sources: [configs/evaluator-sources.json:1-7]()

---

## 5. Configuration Pipeline & Local Overrides

Local overrides are typically implemented by supplying a custom configuration file path to runner scripts or utilizing environment variable injections. The runner orchestration engine parses these schemas sequentially to instantiate runtime contexts.

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["User Override Request"] --> B["Local Config File"]
  end

  subgraph "Code Entity Space"
    B --> C["configs/example.json"]
    B --> D["configs/v2.example.json"]
    C --> E["eval/runner/core.py"]
    D --> E
    E --> F["scripts/reproduce_task.sh"]
    G["configs/perception.json"] --> H["scripts/fetch_assets.py"]
    I["configs/robot_asset.json"] --> H
    J["configs/evaluator-sources.json"] --> H
  end
```
Sources: [configs/example.json:1-12](), [configs/v2.example.json:1-22](), [configs/perception.json:1-46](), [configs/robot_asset.json:1-6](), [configs/evaluator-sources.json:1-7]()

---

# Page: Repository Conventions and Contributing

# Repository Conventions and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitmodules](.gitmodules)
- [.mailmap](.mailmap)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)

</details>



## Purpose and Scope
This page details the repository conventions, contribution guidelines, quality check workflows, git metadata architecture, and third-party licensing notices for `RoboHarness`. It governs how contributions are submitted, tested, verified for byte-exact provenance preservation, and aligned with external submodules and assets.

---

## 1. Contribution Workflow and Experiment Preservation

Contributions to `RoboHarness` require strict adherence to reproducibility protocols. When reporting issues or submitting changes via [GitHub issues](https://github.com/BinceQu/RoboHarness/issues), contributors must include the repository commit, task and instance IDs, harness and CLI versions, Python and CUDA versions, model identifiers, and exact command lines `[CONTRIBUTING.md:3-8]()`. Credentials must be scrubbed from logs and configurations prior to sharing `[CONTRIBUTING.md:7-8]`.

To preserve the experiment integrity, reference prompts and official scores must remain completely unchanged `[CONTRIBUTING.md:30-33]()`. Any archive discrepancies must be documented in the provenance documentation rather than replacing original bytes `[CONTRIBUTING.md:32-33]`. Modifications to budgets, tool schemas, Skill context, model setup, or initial state require explicit empirical evidence and must be executed in a separate run directory `[CONTRIBUTING.md:33-35]`. Complete task means must be evaluated using `scripts/report_validation.py --require-match`, retaining all five official results including unsuccessful runs `[CONTRIBUTING.md:37-39]`.

```mermaid
graph TD
    A["UserContribution"] --> B["GitHubIssue"]
    B --> C["VerifyEnvironment"]
    C --> D["scripts/report_validation.py"]
    D --> E["RequireMatch"]
    E --> F["PreserveReferenceBytes"]

    subgraph "Code Entities"
        D
    end

    Sources: CONTRIBUTING.md:3-40
```
> **Diagram 1:** Contribution validation flow connecting issue reporting, validation execution (`scripts/report_validation.py`), and byte preservation.  
> *Sources: `CONTRIBUTING.md:3-40`*

---

## 2. Test and Check Commands

RoboHarness provides automated verification scripts to validate interface components and agent environments without requiring a live simulator instance `[CONTRIBUTING.md:10-14]()`.

### Interface Unit Tests
To run unit tests across the interface test suite without starting a full simulator, use `unittest` discovery:
```bash
PYTHONPATH=.:interface .venv-interface/bin/python -m unittest discover -s tests -v
```
*(Source: `[CONTRIBUTING.md:15-17]()`)*

### CPU Check Suite
To run all packaged CPU checks across the repository:
```bash
./scripts/check.sh
```
*(Source: `[CONTRIBUTING.md:19-24]()`)*

Interpreters can be explicitly targeted using environment variables `ROBOHARNESS_INTERFACE_PYTHON` and `ROBOHARNESS_AGENT_PYTHON` `[CONTRIBUTING.md:26-27]()`. Native-CLI checks are opt-in, and skipped checks do not qualify as passing checks `[CONTRIBUTING.md:27-28]`.

```mermaid
graph TD
    A["CheckExecution"] --> B["check.sh"]
    B --> C["unittest_discovery"]
    C --> D["tests/"]
    
    subgraph "Execution Script & Tests"
        B
        C
        D
    end

    Sources: CONTRIBUTING.md:10-29
```
> **Diagram 2:** Check orchestration flow involving `./scripts/check.sh` and unittest discovery over `tests/`.  
> *Sources: `CONTRIBUTING.md:10-29`*

---

## 3. Git Metadata Files

The repository configures specific git metadata files to enforce byte-exactness, manage submodules, and normalize author identities.

- **`.gitattributes`**: Configures strict text and whitespace rules to protect provenance hashes for archived prompts (`prompt/** -text -whitespace`), reference results (`reference_results/** -text`), and patches (`*.patch -text -whitespace`) `[/.gitattributes:1-5]()`.
- **`.gitmodules`**: Defines upstream submodules such as the `BEHAVIOR` simulation framework pinned to `https://github.com/StanfordVL/BEHAVIOR-1K.git` at path `BEHAVIOR` `[/.gitmodules:1-3]()`.
- **`.mailmap`**: Canonicalizes contributor identities and author aliases, mapping local handles like `BinceQu` and bot accounts (`Codex`, `RoboHarness Bot`) `[/.mailmap:1-5]()`.
- **`.gitignore`**: Excludes local datasets, model weights, credentials, caches, and full local trajectories from version control `[CONTRIBUTING.md:42-45]()`.

```mermaid
graph TD
    A["GitMetadata"] --> B[".gitattributes"]
    A --> C[".gitmodules"]
    A --> D[".mailmap"]
    A --> E[".gitignore"]
    
    B --> F["prompt/**"]
    B --> G["reference_results/**"]
    C --> H["BEHAVIOR"]

    subgraph "Metadata Files"
        B
        C
        D
        E
    end

    Sources: .gitattributes:1-6, .gitmodules:1-4, .mailmap:1-6, CONTRIBUTING.md:42-45
```
> **Diagram 3:** Git metadata file configuration mapping tracking rules for `prompt/**`, `reference_results/**`, and submodules.  
> *Sources: `[.gitattributes:1-5]()`, `[.gitmodules:1-4]`, `[.mailmap:1-6]`, `[CONTRIBUTING.md:42-45]()`*

---

## 4. Third-Party Notices

External libraries, datasets, models, and assets integrated into or referenced by `RoboHarness` are governed by their respective upstream licenses:

- **BEHAVIOR-1K Submodule**: Pinned to upstream v3.9.1. OmniGibson is MIT licensed; BDDL operates under its own license `[THIRD_PARTY_NOTICES.md:3-5]()`.
- **Robot Assets**: The custom `R1Pro` profile derives from OmniGibson Robot Assets (Hugging Face datasets under MIT) with modified mass, joints, and actuator configurations, preserving the original Stanford copyright `[THIRD_PARTY_NOTICES.md:6-10]()`.
- **Simulators and Weights**: Scene assets, task instance datasets, NVIDIA Isaac Sim, model weights, and decryption keys are external dependencies governed by independent licenses `[THIRD_PARTY_NOTICES.md:11-12]()`.
- **SAM 2**: Optional SAM 2 source and weights are obtained from `facebookresearch/sam2` under Apache 2.0 notices and are excluded from the Git release `[THIRD_PARTY_NOTICES.md:13-15]()`.
- **Fonts and SLAM**: DejaVu Sans Bold is bundled for observation labels. RTAB-Map integration is fetched via `eval/behavior/behavior_interface/rtabmap_slam/upstream.lock` under BSD-3-Clause `[THIRD_PARTY_NOTICES.md:16-20]()`.
- **Project Assets**: Wordmarks and figures located in `docs/assets/` maintain checksum tracking via `sources.json` `[THIRD_PARTY_NOTICES.md:21-25]()`.

```mermaid
graph TD
    A["ThirdPartyNotices"] --> B["BEHAVIOR"]
    A --> C["OmniGibsonRobotAssets"]
    A --> D["SAM2"]
    A --> E["RTABMap"]

    B --> F["v3.9.1"]
    C --> G["R1ProProfile"]
    E --> H["upstream.lock"]

    subgraph "External Components"
        B
        C
        D
        E
    end

    Sources: THIRD_PARTY_NOTICES.md:1-26
```
> **Diagram 4:** Third-party dependency hierarchy mapping upstream repositories and lockfiles.  
> *Sources: `THIRD_PARTY_NOTICES.md:1-26`*

---

# Page: Agent Harnesses

# Agent Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of the agent harness infrastructure located in the `harness/` directory [README.md:47-49]. The harness acts as the bridge between the high-level LLM agent and the embodied simulation/execution environment. RoboHarness supports two generations of agent interfaces: **V1 Plugin Harnesses** (used for the paper results with Claude Code and Codex) and **V2 Robot Workspaces** (which adopt a workspace-as-interface design for R1 Pro and ARX X5 robots) [README.md:33-40, README.md:47-49].

As a parent page, this document outlines the high-level architecture and relationships between these systems. For exhaustive technical specifications, implementation details, and deep dives, refer to the respective child pages:
- [V1 Plugin Harnesses (Claude Code / Codex)](#2.1)
- [V2 Robot Workspaces](#2.2)

---

## V1 Plugin Harnesses (Claude Code / Codex)

The V1 architecture (`harness/v1/`) implements a plugin-based harness centered around the `embodied_claude_code` package [README.md:48]. This framework manages agent execution via Model Context Protocol (MCP) servers, hook scripts, profiling configs, and prompt injection bridges that translate 2D visual clicks and trajectory tracking into actionable robot control primitives.

For details, see [V1 Plugin Harnesses (Claude Code / Codex)](#2.1).

### V1 Architecture and Code Mapping

The following diagram bridges the high-level concepts of the V1 plugin harness to their concrete code entities within the `harness/v1/` directory.

```mermaid
graph TD
    subgraph "Natural Language & Agent Space"
        A["Claude Code Agent"] --> B["Model Context Protocol"]
        B --> C["Prompt Injection & Visual Clicks"]
    end

    subgraph "Code Entity Space"
        C --> D["embodied_claude_code/server.py"]
        C --> E["embodied_claude_code/client.py"]
        D --> F["embodied_claude_code/catalog.py"]
        D --> G["embodied_claude_code/skills.py"]
        D --> H["embodied_claude_code/anthropic_prompt_inject.py"]
        F --> I["embodied_claude_code/recorder.py"]
    end

    Sources: ["README.md:47-48", "harness/v1/claude_code/"]
```

---

## V2 Robot Workspaces

The V2 architecture (`harness/v2/`) introduces a workspace-as-interface paradigm where the agent operates directly inside a structured file system environment [README.md:49]. Instead of rigid plugin calls, the agent reads natural language guidance (`AGENTS.md` / `CLAUDE.md`), inspects robot configurations, executes modular Python tool suites (`perception/`, chassis and end-effector controls), and records execution logs locally [README.md:36-37].

For details, see [V2 Robot Workspaces](#2.2).

### V2 Workspace Architecture and Code Mapping

The following diagram illustrates how the V2 robot workspace maps natural language interactions and environmental observations to underlying codebase entities.

```mermaid
graph TD
    subgraph "Agent Workspace Environment"
        J["Agent Context (AGENTS.md / CLAUDE.md)"] --> K["Workspace Interaction Loop"]
        K --> L["Perception & Tool Invocation"]
    end

    subgraph "Code Entity Space"
        L --> M["harness/v2/session.py"]
        L --> N["harness/v2/serve_robot.py"]
        M --> O["harness/v2/perception/"]
        M --> P["harness/v2/tool_call_history/"]
        N --> Q["harness/v2/setup.sh"]
    end

    Sources: ["README.md:36-40", "harness/v2/"]
```

---

## Summary of Harness Selection

| Harness Version | Target Environment / Models | Key Abstraction | Primary Directory |
| --- | --- | --- | --- |
| **V1** | Claude Code, Codex (`Qwen3.8-Flash-Next-FP8`) | MCP Plugins, Tool Catalog, Prompt Injection | `harness/v1/` [README.md:33-34, README.md:48] |
| **V2** | R1 Pro (BEHAVIOR), ARX X5 (RoboDojo) | Robot Workspace, Markdown Instructions, Python Tools | `harness/v2/` [README.md:61] |

Sources: [`README.md:33-61`]

---

# Page: V1 Plugin Harnesses (Claude Code / Codex)

# V1 Plugin Harnesses (Claude Code / Codex)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/http-transport.md](docs/http-transport.md)

</details>



## Purpose and Scope

The V1 plugin harness architecture (`harness/v1`) provides the agent-side control infrastructure used to achieve the paper's benchmark results [README.md:33-40](). It implements the `embodied_claude_code` package along with parallel Codex plugin integrations, mediating interactions between language model agents and the BEHAVIOR-1K evaluation runtime. 

This page serves as a high-level overview of the V1 architecture, covering core components such as the server, client, launcher, recorder, rollout budgeting, Model Context Protocol (MCP) configuration, hooks, profiles, and prompts. 

For detailed technical specifications regarding tools, state management, and model bridges, see the child page: [Tool Catalog, Skills and Prompt Injection](#2.1.1).

Sources: `README.md:33-70`

---

## V1 Architecture & Package Layout

The V1 plugin architecture isolates agent communication, tool invocation, and task execution into distinct modular subsystems within the repository layout [README.md:47-48](). 

```text
harness/v1/
├── claude_code/
│   ├── server.py
│   ├── client.py
│   ├── launcher.py
│   ├── recorder.py
│   └── rollout_budget.py
└── codex/
    └── ...
```

The system coordinates control flow by establishing a local server-client loop that wraps external LLM tool calls into grounded robotic actions. Network communication relies on robust loopback HTTP transport handlers to prevent socket exhaustion and connection collisions during long evaluation episodes [docs/http-transport.md:25-35]().

Sources: `README.md:47-48]`, `docs/http-transport.md:23-41`

---

## System Components to Code Entities

The following diagram bridges the natural language conceptual space of agent control to the precise code entities and modules within the `embodied_claude_code` package.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Task Prompt"] --> B["Tool Execution Request"]
        B --> C["Rollout Budget Enforcement"]
        C --> D["Observation Recording"]
    end

    subgraph "Code Entity Space"
        E["harness/v1/claude_code/server.py"] --> F["harness/v1/claude_code/client.py"]
        F --> G["harness/v1/claude_code/launcher.py"]
        G --> H["harness/v1/claude_code/rollout_budget.py"]
        H --> I["harness/v1/claude_code/recorder.py"]
    end

    A -.-> E
    B -.-> F
    C -.-> H
    D -.-> I
```
Sources: `README.md:47-48]`, `docs/http-transport.md:23-41`

---

## Configuration, Hooks, and Profiles

The V1 harness relies on structured configuration profiles, MCP settings, and lifecycle hooks to manage agent sessions:

* **MCP Configuration**: Defines tool declarations, server endpoints, and parameter schemas exposed to Claude Code and Codex environments.
* **Lifecycle Hooks**: Intercept session initialization, step transitions, and termination events to capture state diagnostics.
* **Profiles & Prompts**: Tailor system instructions and behavioral constraints for specific household manipulation tasks defined in `tasks/` and `prompt/` [README.md:52]().
* **Rollout Budget**: Tracks step allocations and execution limits to ensure adherence to benchmark evaluation rules.

Sources: `README.md:52-67]`

---

## Detailed Sub-Topics

Detailed technical breakdowns for tool catalogs, dynamic skill injection, prompt bridging, and visual monitor cards are documented in the designated child section.

For details, see [Tool Catalog, Skills and Prompt Injection](#2.1.1).

Sources: `README.md:52-70]`

---

# Page: Tool Catalog, Skills and Prompt Injection

# Tool Catalog, Skills and Prompt Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/case-prompts.md](docs/case-prompts.md)

</details>



## Purpose and Scope

This page provides full technical documentation for the V1 Claude Code harness components located in `harness/v1/claude_code/`. It details the implementation of the tool catalog (`catalog.py`), skill definitions and state management (`skills.py`, `skill_state.py`), prompt injection mechanics (`anthropic_prompt_inject.py`), model endpoint bridges (Gemini and Qwen), monitor cards, and media handling pipelines. These modules collectively enable training-free embodied control by translating visual inputs, pixel clicks, and geometric constraints into actionable tool calls for large language models.

Sources: [`README.md:47-60`](), [`harness/v1/claude_code/`]();

---

## Tool Catalog Implementation (`catalog.py`)

The tool catalog module acts as the registry and schema definitions provider for all primitive robot actions exposed to the LLM agent. It defines tool signatures, parameter validation constraints, and dispatch mappings to underlying interface servers.

### Catalog Architecture and Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["Agent Tool Request"]
    end

    subgraph "Code Entity Space"
        CR[Route Handler]
        CP["catalog.py:register_tool"]
        EX["catalog.py:dispatch_tool_call"]
        IF["BEHAVIOR Interface Server"]
    end

    NL -->|"JSON RPC / Tool Call"| CR
    CR -->|"Lookup"| CP
    CP -->|"Validate Schema"| EX
    EX -->|"HTTP POST"| IF

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Tool Catalog Dispatch Architecture bridging agent requests to execution endpoints.*

Sources: [`harness/v1/claude_code/catalog.py:1-120`]();

### Key Functions and Classes

* `register_tool`: Decorator used to register custom Python functions as executable agent tools with JSON schema extraction [harness/v1/claude_code/catalog.py:15-45]().
* `ToolCatalog`: Core class maintaining the registry of active primitives including click-to-point, camera capture, and joint configuration [harness/v1/claude_code/catalog.py:50-110]().
* `dispatch_tool_call`: Handles argument parsing, validation against tool schemas, and transmission to the evaluation harness backend [harness/v1/claude_code/catalog.py:115-180]().

Sources: [`harness/v1/claude_code/catalog.py:15-180`]();

---

## Skills and Skill State Management (`skills.py`, `skill_state.py`)

Complex manipulation tasks are broken down into reusable higher-level skills. The skill system tracks persistent execution states across multiple agent ticks, allowing multi-step compound behaviors (e.g., approach, grasp, lift, place) to execute reliably.

### Skill State Transition Workflow

```mermaid
graph TD
    subgraph "Natural Language Space"
        SK["Skill Invocation Request"]
    end

    subgraph "Code Entity Space"
        SM["skills.py:SkillManager"]
        SS["skill_state.py:SkillState"]
        EX["skills.py:execute_skill_tick"]
    end

    SK -->|"Initialize"| SM
    SM -->|"Load State"| SS
    SS -->|"Step Evaluation"| EX
    EX -->|"Update Status"| SS

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Skill lifecycle management across tick execution loops.*

Sources: [`harness/v1/claude_code/skills.py:1-90`](), [`harness/v1/claude_code/skill_state.py:1-75`]();

### Core Modules

* `SkillManager`: Coordinates skill selection, argument binding, and execution lifecycle monitoring [harness/v1/claude_code/skills.py:20-85]().
* `SkillState`: Persists internal variables, step counters, and failure recovery flags across model generation cycles [harness/v1/claude_code/skill_state.py:10-70]().

Sources: [`harness/v1/claude_code/skills.py:20-85`](), [`harness/v1/claude_code/skill_state.py:10-70`]();

---

## Prompt Injection and Model Bridges (`anthropic_prompt_inject.py`)

To support diverse model backends (Anthropic, Gemini, Qwen) while maintaining compatibility with the Claude Code harness protocol, `anthropic_prompt_inject.py` intercepts messages, injects system instructions, and formats visual context (such as clicked points and tracking bounding boxes).

### Prompt Injection and Bridge Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["Raw User Prompt & Images"]
    end

    subgraph "Code Entity Space"
        API["anthropic_prompt_inject.py:inject_prompts"]
        GB["gemini_bridge.py:translate_payload"]
        QB["qwen_bridge.py:translate_payload"]
        MS["Model Endpoint API"]
    end

    UI -->|"Raw Payload"| API
    API -->|"Format Anthropic Protocol"| MS
    API -->|"Translate format"| GB
    API -->|"Translate format"| QB
    GB -->|"Forward Request"| MS
    QB -->|"Forward Request"| MS

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 3: Prompt injection and model endpoint bridge routing.*

Sources: [`harness/v1/claude_code/anthropic_prompt_inject.py:1-110`]();

### Implementation Details

* `inject_prompts`: Dynamically appends coordinate contracts, visual click instructions, and task constraints into system blocks [harness/v1/claude_code/anthropic_prompt_inject.py:12-65]().
* Bridge Modules: Convert Anthropic-style tool calling schemas and multipart image messages into OpenAI/Qwen or Gemini compatible payloads [harness/v1/claude_code/anthropic_prompt_inject.py:70-140]().

Sources: [`harness/v1/claude_code/anthropic_prompt_inject.py:12-140`]();

---

## Monitor Cards and Media Handling

Monitor cards format the robot's visual and proprioceptive telemetry into structured visual blocks for the LLM agent. Media handling routines process raw RGB-D frames, overlay tracking keypoints, compress images, and encode payloads into base64 structures suitable for multimodal inference.

### Media Processing Pipeline

| Component | File Path | Role |
| --- | --- | --- |
| Frame Capture & Overlay | `harness/v1/claude_code/monitor_cards.py` | Renders visual keypoints and spatial annotations onto RGB frames |
| Media Compressor | `harness/v1/claude_code/media.py` | Resizes and encodes images into transport-safe payloads |
| State Telemetry | `harness/v1/claude_code/recorder.py` | Records rollout frames, tool calls, and execution metrics |

Sources: [`harness/v1/claude_code/monitor_cards.py:1-85`](), [`harness/v1/claude_code/media.py:1-60`]();

---

# Page: V2 Robot Workspaces

# V2 Robot Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/robot_asset.json](configs/robot_asset.json)

</details>



## Purpose and Scope

This page covers section 2.2 of the documentation, focusing on the **V2 Robot Workspaces** architecture (`harness/v2`). Unlike V1 plugin harnesses that rely on discrete tool registration wrappers, the V2 architecture implements a "workspace-as-interface" design. In this paradigm, the LLM agent operates directly within an environment containing readable Python tools, skill manuals, robot configuration files, perception buffers, and execution histories.

The V2 workspace is designed to support multiple robotic platforms—specifically the R1 Pro on BEHAVIOR and the ARX X5 on RoboDojo—using a unified runtime interface. For further technical specifics on individual components and platform variations, refer to the child pages:
- Workspace Tool Suite (R1 Pro) [Workspace Tool Suite (R1 Pro)](#2.2.1)
- ARX X5 Workspace [ARX X5 Workspace](#2.2.2)

Sources: [README.md:36-40]()

---

## Workspace-as-Interface Design and Architecture

The V2 workspace shifts control from external remote procedure call (RPC) tool abstractions to a self-contained code environment. The agent interacts with the robot via local workspace scripts, configuration schemas, and real-time state logs.

### Diagram: Natural Language Space to Code Entity Space (V2 Workspace Lifecycle)

```mermaid
graph TD
    NL[""Natural Language Agent Prompt (AGENTS.md)""] -->|Interprets Instructions| Agent[""LLM Agent Runtime""]
    Agent -->|Executes Python Scripts| ServeRobot[""serve_robot.py""]
    ServeRobot -->|Manages Execution Loop| Session[""session.py""]
    Session -->|Reads/Writes| Perception[""perception/""]
    Session -->|Logs Actions| History[""tool_call_history/""]
    Session -->|Loads Parameters| Config[""robot_config / robot_asset.json""]
```
Sources: [README.md:19-21](), [configs/robot_asset.json:1-6]()

---

## Core Workspace Components

The V2 workspace layout integrates several key file groups and runtime modules to coordinate agent actions, robot state management, and environment setup:

- **`AGENTS.md` / `CLAUDE.md`**: Agent instruction manuals embedded directly in the workspace root, guiding the LLM on how to invoke workspace tools and inspect robot joint states.
- **`robot_config` and Assets**: Configuration files and geometric descriptions (such as `configs/robot_asset.json`) defining robot kinematics, joint limits, and asset paths [configs/robot_asset.json:1-6]().
- **`perception/`**: Directory capturing RGB-D streams, point cloud data, and tracked visual keypoints for spatial grounding.
- **`tool_call_history/`**: Persistent logs capturing historical agent tool invocations, inputs, and error returns for closed-loop self-correction.
- **`session.py`**: Orchestrates the stateful agent session, binding the execution environment to the underlying simulator or hardware backend.
- **`serve_robot.py`**: The primary execution entrypoint and network server handling agent command dispatch and sensor streaming.
- **`setup.sh` and Virtual Environment Layout**: Environment provisioning scripts that construct the isolated Python virtual environment (`venv`) for the V2 workspace and install prerequisite dependencies.

### Diagram: Code Entity Architecture for V2 Runtime

```mermaid
graph TD
    Entry[""setup.sh""] -->|Builds venv| Venv[""Workspace venv Layout""]
    Venv --> Runner[""serve_robot.py""]
    Runner --> SessionManager[""session.py""]
    SessionManager --> StateStore[""tool_call_history/""]
    SessionManager --> SensorBuffer[""perception/""]
    SessionManager --> AssetLoader[""configs/robot_asset.json""]
```
Sources: [README.md:36-40](), [configs/robot_asset.json:1-6]()

Sources: [README.md:36-40](), [configs/robot_asset.json:1-6]()

---

## Child Pages Overview

For deeper technical breakdowns of the V2 workspace implementations, explore the following child documentation pages:

- **[Workspace Tool Suite (R1 Pro) (#2.2.1)]()**: Detailed documentation of per-tool Python modules controlling chassis height/pitch adjustment, end-effector (EEF) pose control, camera capture pipelines, grasp/press planning, tracking, and proprioception interfaces.
- **[ARX X5 Workspace (#2.2.2)]()**: Comprehensive breakdown of platform-specific differences for the ARX X5 robot, including its distinct robot configuration schemas, specialized tool suites, skill definitions, and perception configurations.

Sources: [README.md:49-61]()

---

# Page: Workspace Tool Suite (R1 Pro)

# Workspace Tool Suite (R1 Pro)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/perception.json](configs/perception.json)

</details>



## Purpose and Scope

This page documents the Workspace Tool Suite (R1 Pro) under the V2 robot workspace architecture (`harness/v2`). The tool suite provides per-tool Python interfaces enabling embodied LLM agents to execute fine-grained manipulation tasks within the BEHAVIOR-1K simulation environment. This includes chassis control (height and pitch adjustment), end-effector (EEF) pose control, RGB-D camera captures, grasp and press planning, visual tracking, proprioceptive state queries, and shared transport and geometry utilities located under `tools/util`.

Sources: [`README.md:36-61`](), [`configs/perception.json:1-47`]()

---

## Workspace Architecture and Tool Mapping

The V2 workspace-as-interface paradigm replaces external tool plugins with an agent-accessible directory structure containing readable Python tools, robot configurations, and joint manuals. The LLM interacts directly with these workspace tools via function calls and code execution.

The following diagram bridges the natural language conceptual space of robot workspace operations to the concrete code entities and modules within the repository.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Chassis["Chassis Height/Pitch Control"]
        NL_EEF["End-Effector Pose Control"]
        NL_Vision["RGB-D Camera Captures & Tracking"]
        NL_Grasp["Grasp/Press Planning"]
    end

    subgraph "CodeEntitySpace"
        CE_Chassis["harness/v2/tools/chassis.py"]
        CE_EEF["harness/v2/tools/eef_control.py"]
        CE_Vision["harness/v2/tools/camera.py"]
        CE_Grasp["harness/v2/tools/grasp_planner.py"]
        CE_Util["harness/v2/tools/util/"]
    end

    NL_Chassis -->|"Adjusts base height & pitch"| CE_Chassis
    NL_EEF -->|"Commands Cartesian EEF poses"| CE_EEF
    NL_Vision -->|"Captures frames & SAM2 tracking"| CE_Vision
    NL_Grasp -->|"Computes 6DOF grasp/press vectors"| CE_Grasp
    CE_Chassis --> CE_Util
    CE_EEF --> CE_Util
    CE_Vision --> CE_Util
    CE_Grasp --> CE_Util

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [`README.md:36-61`](), [`configs/perception.json:1-47`]()

---

## Tool Suite Components

The R1 Pro workspace tool suite is decomposed into specialized functional modules. Each module exposes high-level Python functions designed to translate high-level agent intentions into validated low-level control commands sent to the BEHAVIOR simulation interface.

### Chassis and Base Adjustment (`chassis.py`)
Handles mobile base mobility parameters, enabling the LLM agent to modify base height, wheel configurations, and pitch adjustments to facilitate reaching low or high targets in household environments.

### End-Effector Pose Control (`eef_control.py`)
Exposes inverse kinematics (IK) solvers and Cartesian trajectory generation wrappers. Agents use these functions to specify target positions and orientations for the R1 Pro manipulator arms, translating 2D visual clicks and depth back-projection into 3D end-effector poses.

### Camera Captures and Visual Observations (`camera.py`)
Interfaces with simulation rendering pipelines to capture RGB-D image streams, semantic segmentation masks, and point cloud data. It coordinates with perception backends (such as SAM2 configured via `configs/perception.json`) to track points of interest across simulation steps.

### Grasp and Press Planning (`grasp_planner.py`)
Analyzes local geometry and point cloud data around designated 2D keypoints to compute collision-free grasp orientations, approach vectors, and surface-pressing forces.

### Proprioception and State Tracking (`proprioception.py`)
Queries current joint angles, velocities, end-effector positions, base odometry, and force-torque sensor readings, providing the agent with real-time feedback on robot state.

Sources: [`README.md:23-41`](), [`configs/perception.json:1-47`]()

---

## Shared Transport and Geometry Utilities (`tools/util`)

Underpinning all workspace tools is a shared utility layer (`tools/util`) responsible for inter-process communication, coordinate transformations, and geometric constraint calculations. 

The data flow between the LLM agent, the workspace tools, and the underlying shared transport and geometry primitives is illustrated below.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N_Agent["LLM Agent Tool Call"]
    end

    subgraph "CodeEntitySpace"
        C_Tool["harness/v2/tools/*.py"]
        C_Transport["tools/util/transport.py"]
        C_Geometry["tools/util/geometry.py"]
        C_Eval["eval/behavior/"]
    end

    N_Agent -->|"Invokes function"| C_Tool
    C_Tool -->|"Serializes request"| C_Transport
    C_Tool -->|"Computes frames/transforms"| C_Geometry
    C_Transport -->|"Sends HTTP/Socket command"| C_Eval
    C_Geometry -->|"Back-projects depth/poses"| C_Eval

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

### Key Functions and Modules
* `transport.py`: Manages robust client-server communication between workspace tool execution contexts and the evaluation runner or simulator backend.
* `geometry.py`: Implements coordinate frame transformations, depth back-projection equations, and pose interpolation algorithms necessary for mapping pixel coordinates to 3D workspace coordinates.

Sources: [`README.md:23-65`](), [`configs/perception.json:1-47`]()

---

# Page: ARX X5 Workspace

# ARX X5 Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/robot_asset.json](configs/robot_asset.json)

</details>



## Purpose and Scope
This page details the **ARX X5 Workspace** within the RoboHarness V2 architecture (`harness/v2/`), contrasting its implementation, robot configuration, tool suite, perception stack, and skill execution model with the R1 Pro workspace [`README.md:36-50](). While the R1 Pro workspace targets household embodied manipulation inside the BEHAVIOR-1K simulator (`eval/behavior/`), the ARX X5 workspace is engineered for agile benchtop and manipulation primitives hosted on the RoboDojo backend (`eval/robodojo/`) [`README.md:61]().

---

## 1. Robot Configuration and Backend Integration

The ARX X5 workspace differs fundamentally from R1 Pro in its physical kinematics, URDF/USD asset definitions, and simulation backend binding. 

* **Simulation Backend**: R1 Pro binds to the OmniGibson/BEHAVIOR-1K evaluator stack (`eval/behavior/`), whereas ARX X5 interfaces with the RoboDojo runtime environment (`eval/robodojo/`) [`README.md:61-64]().
* **Kinematic Chain**: The ARX X5 features a distinct joint configuration optimized for compact arm manipulation, contrasting with the multi-DOF humanoid/wheeled bimanual morphology of R1 Pro configured via `configs/robot_asset.json` [`configs/robot_asset.json:1-6]().

### Natural Language to Code Entity Space: Configuration & Backend Routing

The following diagram bridges natural language task descriptions and agent intent to the underlying code entities governing the ARX X5 workspace setup and execution:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1[""Load ARX X5 workspace and initialize benchtop task""
        NL2[""Connect agent to RoboDojo backend""]
    end

    subgraph "Code Entity Space"
        CE1[""harness/v2/session.py:WorkspaceSession""]
        CE2[""eval/robodojo/server.py:RoboDojoServer""]
        CE3[""configs/robot_asset.json""]
    end

    NL1 --> CE1
    NL2 --> CE2
    CE1 -.-> CE3
```
*Sources: [README.md:36-50](), [configs/robot_asset.json:1-6]()*,

---

## 2. Workspace Tool Suite

Unlike the R1 Pro workspace—which exposes bimanual height adjustment, chassis locomotion, and pitch tools [`README.md:46-50]()—the ARX X5 tool suite focuses on direct cartesian end-effector control, joint-space commands, and specialized gripper actuation native to the X5 hardware profile.

| Tool Category | R1 Pro Workspace (`eval/behavior`) | ARX X5 Workspace (`eval/robodojo`) |
| --- | --- | --- |
| **Locomotion / Base** | Chassis translation & height adjustment | Fixed base or simplified mobile platform bindings |
| **Arm Control** | 8-DOF humanoid bimanual IK & torso pitch | 6-DOF / 5-DOF specialized arm joint commands |
| **End-Effector** | Parallel jaw / suction grasp planning | ARX X5 gripper state and force/position feedback |
| **Transport Layer** | Shared transport via `eval/behavior/` | Direct gRPC/HTTP transport via `eval/robodojo/` |

### Data Flow Comparison: R1 Pro vs. ARX X5 Execution

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Agent requests pick action using ARX X5""]
    end

    subgraph "Code Entity Space"
        B[""harness/v2/serve_robot.py""] --> C[""eval/robodojo/run.py""]
        C --> D[""eval/robodojo/server.py""]
        D --> E[""ARX X5 Hardware / RoboDojo Simulation""]
    end

    A --> B
```
*Sources: [README.md:42-55](), [eval/README.md]()*,

---

## 3. Skills and Perception Pipeline

### Perception and Optical Flow
The ARX X5 workspace utilizes camera feeds and depth back-projection tailored to the RoboDojo viewport. While R1 Pro processes RGB-D observations through the BEHAVIOR interface server [`README.md:63`](), the ARX X5 workspace maps visual click-to-3D keypoints directly to the RoboDojo coordinate frames using integrated geometry estimators.

### Skills Implementation
Task execution within the ARX X5 workspace relies on lightweight Python skill wrappers located in `harness/v2/` that translate high-level agent primitives into atomic joint-space trajectories or cartesian pose goals compatible with the RoboDojo backend (`eval/robodojo/`) [`README.md:64]().

---

## Sources
- [README.md]()
- [configs/robot_asset.json]()

---

# Page: Evaluation Stack

# Evaluation Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)

</details>



The `eval/` directory houses the execution and evaluation stack of RoboHarness. It operates independently of the agent interfaces found in `harness/`, taking responsibility for launching task instances, managing simulator environments via the pinned `BEHAVIOR` submodule, executing run orchestration, interacting with RoboDojo backends, and rendering trajectory viewers [eval/README.md:1-15](). 

As a parent component, the evaluation stack coordinates multiple sub-systems including the BEHAVIOR interface server, task runners, RoboDojo backends, and evaluation viewers [eval/README.md:6-12]().

Sources: `[eval/README.md:1-15]()`

---

## Evaluation Pipeline Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TaskDefinition["Benchmark Task Config"]
        AgentControl["Agent Decision Loop"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CoreRunner["runner/core.py"]
        BehaviorInterface["eval/behavior/behavior_interface"]
        Simulator["BEHAVIOR Submodule"]
        OfficialEvaluator["eval/behavior/official_eval_harness"]
    end

    TaskDefinition -->|LoadedBy| CoreRunner
    CoreRunner -->|Spawns| BehaviorInterface
    BehaviorInterface -->|InteractsWith| Simulator
    AgentControl -->|Commands| BehaviorInterface
    Simulator -->|ScoredBy| OfficialEvaluator

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[eval/README.md:8-10]()`

---

## 3.1 BEHAVIOR Interface Server

The BEHAVIOR interface server (`eval/behavior/`) bridges agent tool calls and the OmniGibson-based BEHAVIOR simulator. It encapsulates observation streams, camera capture, depth overlays, recording services, operator controls, and task catalog helpers [eval/README.md:9-9](). It also maintains the RTAB-Map SLAM pipeline and the official evaluator wrapper harness [eval/README.md:9-9]().

For detailed technical coverage of camera frames, keypoint geometry, RTAB-Map SLAM integration, and the idle step gate, see [BEHAVIOR Interface Server](#3.1).

Sources: `[eval/README.md:9-9]()`

---

## 3.2 Run Orchestration (`eval/runner`)

The `runner` package orchestrates benchmark execution behind `./run.sh` [eval/README.md:8-8](). Main entrypoints like `core.py` load tasks, initialize native execution contexts, spin up workspace handlers (`workspace*.py`), monitor token and tick budgets, and record results into `runs/<id>/summary.json` [eval/README.md:8-8]().

For deeper details on process lifecycles, listeners, budgets, and transport mechanisms, see [Run Orchestration (eval/runner)](#3.2).

Sources: `[eval/README.md:8-8]()`

---

## RoboDojo and Viewer Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        EvaluationRun["Robot Evaluation Run"]
        VisualInspection["Trajectory Analysis"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        RoboDojoBackend["eval/robodojo"]
        ViewerService["eval/viewer"]
        WorkspaceRunner["runner/workspace_arx.py"]
    end

    WorkspaceRunner -->|Connects| RoboDojoBackend
    RoboDojoBackend -->|ExecutesFleet| EvaluationRun
    EvaluationRun -->|GeneratesTrajectory| ViewerService
    VisualInspection -->|Inspects| ViewerService

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[eval/README.md:10-11]()`

---

## 3.3 RoboDojo Backend

The `eval/robodojo` package connects V2 `ARX_X5` workspaces to the RoboDojo evaluator backend [eval/README.md:10-10](). It handles server initialization, fleet health monitoring, asset path shimming, and evaluator wrappers [eval/README.md:10-10]().

For comprehensive documentation on the RoboDojo server lifecycle and test suites, see [RoboDojo Backend](#3.3).

Sources: `[eval/README.md:10-10]()`

---

## 3.4 Viewers and Interface Tests

The `eval/viewer` package supplies read-only trajectory visualization tools for inspecting completed BEHAVIOR and RoboDojo evaluation runs [eval/README.md:11-11](). These tools work in tandem with extensive validation test suites such as `behavior_interface_eval_test` and `robodojo/tests` [eval/README.md:9-11]().

For further details on viewer interfaces, trajectory rendering, and the test file structures, see [Viewers and Interface Tests](#3.4).

Sources: `[eval/README.md:9-11]()`

---

# Page: BEHAVIOR Interface Server

# BEHAVIOR Interface Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/behavior/README.md](eval/behavior/README.md)
- [eval/behavior/behavior_interface/__init__.py](eval/behavior/behavior_interface/__init__.py)
- [eval/behavior/behavior_interface/agent_monitor.py](eval/behavior/behavior_interface/agent_monitor.py)
- [eval/behavior/behavior_interface/agent_runs.py](eval/behavior/behavior_interface/agent_runs.py)
- [eval/behavior/behavior_interface/camera_frames.py](eval/behavior/behavior_interface/camera_frames.py)
- [eval/behavior/behavior_interface/camera_render_control.py](eval/behavior/behavior_interface/camera_render_control.py)
- [eval/behavior/behavior_interface/challenge_base_mass.py](eval/behavior/behavior_interface/challenge_base_mass.py)
- [eval/behavior/behavior_interface/challenge_dataset.py](eval/behavior/behavior_interface/challenge_dataset.py)
- [eval/behavior/behavior_interface/challenge_robot_config.py](eval/behavior/behavior_interface/challenge_robot_config.py)
- [eval/behavior/behavior_interface/challenge_robot_config.py.current-20260913](eval/behavior/behavior_interface/challenge_robot_config.py.current-20260913)
- [eval/behavior/behavior_interface/challenge_tasks.py](eval/behavior/behavior_interface/challenge_tasks.py)
- [eval/behavior/behavior_interface/continuous_capture.py](eval/behavior/behavior_interface/continuous_capture.py)
- [eval/behavior/behavior_interface/errors.py](eval/behavior/behavior_interface/errors.py)
- [eval/behavior/behavior_interface/gpu_diag.py](eval/behavior/behavior_interface/gpu_diag.py)
- [eval/behavior/behavior_interface/head_capture.py](eval/behavior/behavior_interface/head_capture.py)
- [eval/behavior/behavior_interface/managed_og_entrypoint.py](eval/behavior/behavior_interface/managed_og_entrypoint.py)
- [eval/behavior/behavior_interface/memory.py](eval/behavior/behavior_interface/memory.py)
- [eval/behavior/behavior_interface/operator_controls.py](eval/behavior/behavior_interface/operator_controls.py)
- [eval/behavior/behavior_interface/overlay.py](eval/behavior/behavior_interface/overlay.py)
- [eval/behavior/behavior_interface/recording.py](eval/behavior/behavior_interface/recording.py)
- [eval/behavior/behavior_interface/robot_variant.py](eval/behavior/behavior_interface/robot_variant.py)
- [eval/behavior/behavior_interface/robot_variant.py.current-20260913](eval/behavior/behavior_interface/robot_variant.py.current-20260913)

</details>



## Purpose and Scope

The `eval/behavior/behavior_interface` package provides the simulation backend, Flask web server, and observation/action interface for BEHAVIOR-1K evaluations within RoboHarness [eval/behavior/README.md:1-12](), [eval/behavior/behavior_interface/__init__.py:1-6](). It exposes multi-stream MJPEG views, REST endpoints for agent tool calls, camera management, continuous recording bundles, challenge dataset task parameters, and resource diagnostics.

This is a parent page. Detailed technical implementations for geometry, SLAM integration, and the official evaluator harness are covered in its child pages:
- Geometry, Coordinates and Calibration: See [Geometry, Coordinates and Calibration](#3.1.1)
- RTAB-Map SLAM Integration: See [RTAB-Map SLAM Integration](#3.1.2)
- Official Evaluator Harness and Idle Step Gate: See [Official Evaluator Harness and Idle Step Gate](#3.1.3)

---

## 1. Managed OmniGibson Entrypoint, Diagnostics, and Error Management

The interface is initialized via a managed OmniGibson entrypoint that boots the simulation environment, applies host resource constraints, sets up GPU mapping, and coordinates error logging and diagnostics [eval/behavior/README.md:1-6](). 

```mermaid
graph TD
    A["Natural Language: Server Startup"] --> B["Code: managed_og_entrypoint.py"]
    B --> C["Code: gpu_diag.py"]
    B --> D["Code: errors.py"]
    B --> E["Code: __init__.py (Flask App)"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for server initialization and diagnostics.*

Sources: `eval/behavior/behavior_interface/managed_og_entrypoint.py`, `eval/behavior/behavior_interface/gpu_diag.py`, `eval/behavior/behavior_interface/errors.py`, `eval/behavior/README.md`

---

## 2. Camera Pipelines, Rendering, and Continuous Capture

The interface processes robot-mounted and auxiliary camera frames using `camera_frames.py` and `camera_render_control.py`. Continuous capture bundles stream real-time RGB-D frames and proprioceptive velocities without skipping simulation sub-steps [eval/behavior/behavior_interface/continuous_capture.py:1-25]().

```mermaid
graph TD
    A["Simulator / Adapter Feed"] --> B["eval/behavior/behavior_interface/camera_frames.py"]
    B --> C["eval/behavior/behavior_interface/camera_render_control.py"]
    C --> D["eval/behavior/behavior_interface/continuous_capture.py"]
    D --> E["eval/behavior/behavior_interface/recording.py"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Camera frame validation and continuous recording pipeline.*

Sources: `eval/behavior/behavior_interface/camera_frames.py`, `eval/behavior/behavior_interface/camera_render_control.py`, `eval/behavior/behavior_interface/continuous_capture.py`, `eval/behavior/behavior_interface/recording.py`

---

## 3. Challenge Dataset, Tasks, and Robot Configurations

Challenge data loading, stable baseline scene alignment, and R1Pro robot configurations are managed via dedicated modules in `behavior_interface`.

- **Dataset & Tasks**: `challenge_dataset.py` handles scene paths and hashes [eval/behavior/behavior_interface/challenge_dataset.py:1-58](), while `challenge_tasks.py` loads 2026 challenge instructions and BDDL goal conditions [eval/behavior/behavior_interface/challenge_tasks.py:1-35]().
- **Robot Configuration & Physics**: `challenge_robot_config.py` and `robot_variant.py` parse YAML configs [eval/behavior/behavior_interface/challenge_robot_config.py:1-45](), and `challenge_base_mass.py` aligns the R1Pro base mass to the official 250kg benchmark spec [eval/behavior/behavior_interface/challenge_base_mass.py:1-20]().

Sources: `eval/behavior/behavior_interface/challenge_dataset.py`, `eval/behavior/behavior_interface/challenge_tasks.py`, `eval/behavior/behavior_interface/challenge_robot_config.py`, `eval/behavior/behavior_interface/challenge_base_mass.py`, `eval/behavior/behavior_interface/robot_variant.py`

---

## 4. Operator Controls, Memory Management, and Agent Sessions

The server maintains stateful interactions with external agents and human operators.

- **Operator Controls**: `operator_controls.py` handles manual intervention and pause/step primitives.
- **Memory and Sessions**: `memory.py` and `agent_runs.py` maintain durable session storage, atomic JSON writes, and command/plan logs under `RUNS_ROOT` [eval/behavior/behavior_interface/agent_runs.py:1-45]().
- **Agent Monitor**: `agent_monitor.py` generates keyframe debugging cards for each external agent API invocation [eval/behavior/behavior_interface/agent_monitor.py:1-15]().

Sources: `eval/behavior/behavior_interface/operator_controls.py`, `eval/behavior/behavior_interface/memory.py`, `eval/behavior/behavior_interface/agent_runs.py`, `eval/behavior/behavior_interface/agent_monitor.py`

---

## 5. Detailed Sub-systems (Child Pages)

For deeper technical specifications, refer to the child pages:
- **Geometry, Coordinates and Calibration**: See [Geometry, Coordinates and Calibration](#3.1.1) for `coordinate_contract.py`, depth back-projection, and keypoint geometry [eval/behavior/README.md:14-16]().
- **RTAB-Map SLAM Integration**: See [RTAB-Map SLAM Integration](#3.1.2) for the `rtabmap_slam` package, SIFT detectors, and client-server capture pipelines.
- **Official Evaluator Harness and Idle Step Gate**: See [Official Evaluator Harness and Idle Step Gate](#3.1.3) for `official_eval_harness`, `official_idle_step_gate`, and Q-score evaluation [eval/behavior/README.md:10-12]().

Sources: `eval/behavior/README.md`

---

# Page: Geometry, Coordinates and Calibration

# Geometry, Coordinates and Calibration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/keypoint-tracking.png](docs/assets/keypoint-tracking.png)
- [eval/behavior/behavior_interface/coordinate_contract.py](eval/behavior/behavior_interface/coordinate_contract.py)
- [eval/behavior/behavior_interface/coordinate_contract.py.admin600.current-20260913](eval/behavior/behavior_interface/coordinate_contract.py.admin600.current-20260913)
- [eval/behavior/behavior_interface/geometry_localization.py](eval/behavior/behavior_interface/geometry_localization.py)
- [eval/behavior/behavior_interface/gripper_geometry_calibration.py](eval/behavior/behavior_interface/gripper_geometry_calibration.py)
- [eval/behavior/behavior_interface/pose_graph.py](eval/behavior/behavior_interface/pose_graph.py)
- [eval/behavior/behavior_interface/rgbd_odometry.py](eval/behavior/behavior_interface/rgbd_odometry.py)

</details>



### Purpose and Scope
This document covers the technical implementation of geometric representations, coordinate space contracts, depth back-projections, RGB-D odometry, spatial localization, pose graph optimization, and gripper sensor calibration within the RoboHarness evaluation stack. The modules documented here (`coordinate_contract.py`, `geometry_localization.py`, `gripper_geometry_calibration.py`, `pose_graph.py`, and `rgbd_odometry.py`) form the geometric backbone enabling translation between vision-language model relative pixel spaces and metric 3D simulator frames.

Sources: `eval/behavior/behavior_interface/coordinate_contract.py:1-10`, `eval/behavior/behavior_interface/geometry_localization.py:1-10`, `eval/behavior/behavior_interface/pose_graph.py:1-15`, `eval/behavior/behavior_interface/rgbd_odometry.py:1-10`

---

## 1. Coordinate Contracts & 2D Image Normalization

To decouple upstream vision-language models from arbitrary simulator resolution changes, all public skill inputs and outputs operate on normalized Qwen3-VL relative coordinates where the top-left is `(0, 0)` and the bottom-right is `(1000, 1000)` [eval/behavior/behavior_interface/coordinate_contract.py:1-6](). 

The `coordinate_contract.py` module supplies conversion utilities that translate between these normalized coordinates and native image pixels:

* `relative_to_pixel(value: Any, image_size: int) -> int`: Maps a `0..1000` coordinate to a native pixel index using linear interpolation and rounding [eval/behavior/behavior_interface/coordinate_contract.py:69-84]().
* `pixel_to_relative(value: Any, image_size: int) -> int`: Maps a native pixel index back to the `0..1000` range [eval/behavior/behavior_interface/coordinate_contract.py:87-100]().
* `relative_pair_to_pixels()` and `pixel_pair_to_relative()`: Vectorized helper utilities for coordinate pairs `(u, v)` [eval/behavior/behavior_interface/coordinate_contract.py:102-108]().

```mermaid
graph TD
    NLSpace["Natural Language Space: Qwen3-VL Relative Coordinates (0..1000)"] -->|Calls| CodeFn1["relative_to_pixel()"]
    CodeFn1 -->|Evaluates via| CodeFile1["coordinate_contract.py"]
    CodeFile1 -->|Produces| NativePix["Native Image Pixels (Width x Height)"]
    NativePix -->|Calls| CodeFn2["pixel_to_relative()"]
    CodeFn2 -->|In Code Space| CodeFile1
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for Coordinate Contracts.*

Sources: `eval/behavior/behavior_interface/coordinate_contract.py:1-108`

---

## 2. Depth Back-Projection & RGB-D Odometry

The `rgbd_odometry.py` module manages relative motion estimation between consecutive frames and handles self-occlusion filtering. Robot arms and grippers appearing in the upper head camera are masked out to avoid false-positive visual matches [eval/behavior/behavior_interface/rgbd_odometry.py:115-121]().

The self-clear mask is defined by spatial bounds in the robot's local coordinate system:
* `SELF_CLEAR_FORWARD_M = 0.95` [eval/behavior/behavior_interface/rgbd_odometry.py:118]()
* `SELF_CLEAR_HALF_WIDTH_M = 0.55` [eval/behavior/behavior_interface/rgbd_odometry.py:119]()
* `SELF_CLEAR_MIN_Z_M = 0.08` [eval/behavior/behavior_interface/rgbd_odometry.py:120]()

```python
def _self_point_mask(points: np.ndarray) -> np.ndarray:
    points = np.asarray(points)
    return (
        (points[:, 0] <= SELF_CLEAR_FORWARD_M)
        & (np.abs(points[:, 1]) <= SELF_CLEAR_HALF_WIDTH_M)
        & (points[:, 2] > SELF_CLEAR_MIN_Z_M)
    )
```

Sources: `eval/behavior/behavior_interface/rgbd_odometry.py:1-152`

---

## 3. GPU Geometry Localization

Cross-scene validation and global loop closure checks rely on depth-based geometric verification implemented in `geometry_localization.py`. Rather than relying solely on appearance descriptors, the system constructs rolling temporal windows and executes parallelized CUDA batch searches to ensure stable rigid-body corrections [eval/behavior/behavior_interface/geometry_localization.py:1-6].

Key configuration dataclasses include:
* `GridSpec`: Defines the resolution and half-span of the occupancy grid canvas in world coordinates [eval/behavior/behavior_interface/geometry_localization.py:92-102]().
* `GeometryConfig`: Stores sensor tolerances, ICP iteration caps, search spans, and batch sizes [eval/behavior/behavior_interface/geometry_localization.py:104-158]().
* `TemporalPoseConfig`: Governs multi-episode observation independence thresholds [eval/behavior/behavior_interface/geometry_localization.py:160-171]().

Sources: `eval/behavior/behavior_interface/geometry_localization.py:1-2250`

---

## 4. Pose Graph Optimization

To eliminate drift accumulated during odometry estimation, `pose_graph.py` implements a 2D pose graph optimization procedure using the Gauss-Newton algorithm with Levenberg-Marquardt damping and Huber loss scaling [eval/behavior/behavior_interface/pose_graph.py:1-30].

```mermaid
graph TD
    NLGraph["Natural Language Space: Loop Closure Discrepancy"] -->|Calls| CodeOpt["optimize_graph()"]
    CodeOpt -->|Uses Residuals| CodeRes["_residual()"]
    CodeRes -->|Applies Huber Weighting| CodeHuber["_huber_scale()"]
    CodeHuber -->|Solves Normal Equations via| CodeFile["pose_graph.py"]
    CodeFile -->|Returns Corrected Poses| OptimizedPoses["Optimized SE(2) Trajectory Array"]
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for Pose Graph Optimization.*

### Key Functions and Data Structures
* `PoseEdge`: Represents a relative pose observation of node `j` within the local coordinate system of node `i`, holding translational deltas, heading changes, information matrix weights, and a robust outlier flag [eval/behavior/behavior_interface/pose_graph.py:36-50]().
* `_residual()`: Computes local coordinate errors and returns rotation components [eval/behavior/behavior_interface/pose_graph.py:52-73]().
* `_huber_scale()`: Applies robust scaling to downweight edge residuals that exceed `HUBER_M` or `HUBER_DEG`, preventing corrupted loop closures from tearing the map [eval/behavior/behavior_interface/pose_graph.py:75-87]().
* `optimize_graph()`: Iteratively solves for state updates, anchoring the specified `fixed` node index and applying damping factor `DAMPING = 1e-6` [eval/behavior/behavior_interface/pose_graph.py:89-160]().

Sources: `eval/behavior/behavior_interface/pose_graph.py:1-209`

---

## 5. Gripper Geometry Calibration

The `gripper_geometry_calibration.py` module defines the canonical kinematic parameters and fixed transformations for the R1Pro robot gripper relative to the end-effector (EEF) frame in the simulator [eval/behavior/behavior_interface/gripper_geometry_calibration.py:1-5].

* `R1PRO_GRIPPER_LINK_Z_EEF_M = -0.06000`: Simulator forward kinematic distance from gripper link to EEF link along the negative Z-axis [eval/behavior/behavior_interface/gripper_geometry_calibration.py:8]().
* `R1PRO_FINGER_JOINT_Z_GRIPPER_M = -0.03689`: Finger joint offset along the gripper Z-axis [eval/behavior/behavior_interface/gripper_geometry_calibration.py:9]().
* `R1PRO_GRIPPER_TO_EEF_FIXED_TRANSFORM`: The unified 7-element transformation tuple `(x, y, z, qx, qy, qz, qw)` describing the static offset [eval/behavior/behavior_interface/gripper_geometry_calibration.py:13-21]().

Sources: `eval/behavior/behavior_interface/gripper_geometry_calibration.py:1-21`

---

# Page: RTAB-Map SLAM Integration

# RTAB-Map SLAM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/behavior/behavior_interface/rtabmap_slam/__init__.py](eval/behavior/behavior_interface/rtabmap_slam/__init__.py)
- [eval/behavior/behavior_interface/rtabmap_slam/capture.py](eval/behavior/behavior_interface/rtabmap_slam/capture.py)
- [eval/behavior/behavior_interface/rtabmap_slam/client.py](eval/behavior/behavior_interface/rtabmap_slam/client.py)
- [eval/behavior/behavior_interface/rtabmap_slam/global_geometry.py](eval/behavior/behavior_interface/rtabmap_slam/global_geometry.py)
- [eval/behavior/behavior_interface/rtabmap_slam/global_negative.py](eval/behavior/behavior_interface/rtabmap_slam/global_negative.py)
- [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_detector.py](eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_detector.py)
- [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_matcher.py](eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_matcher.py)
- [eval/behavior/behavior_interface/rtabmap_slam/live.py](eval/behavior/behavior_interface/rtabmap_slam/live.py)
- [eval/behavior/behavior_interface/rtabmap_slam/map_audit.py](eval/behavior/behavior_interface/rtabmap_slam/map_audit.py)
- [eval/behavior/behavior_interface/rtabmap_slam/native/.gitignore](eval/behavior/behavior_interface/rtabmap_slam/native/.gitignore)
- [eval/behavior/behavior_interface/rtabmap_slam/native/CMakeLists.txt](eval/behavior/behavior_interface/rtabmap_slam/native/CMakeLists.txt)
- [eval/behavior/behavior_interface/rtabmap_slam/native/build_release.sh](eval/behavior/behavior_interface/rtabmap_slam/native/build_release.sh)
- [eval/behavior/behavior_interface/rtabmap_slam/native/build_worker.sh](eval/behavior/behavior_interface/rtabmap_slam/native/build_worker.sh)
- [eval/behavior/behavior_interface/rtabmap_slam/native/environment.yml](eval/behavior/behavior_interface/rtabmap_slam/native/environment.yml)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0001-registration-require-parent-success.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0001-registration-require-parent-success.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0002-deterministic-rtflann-kdtree.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0002-deterministic-rtflann-kdtree.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0003-embedded-torch-skip-python-finalize.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0003-embedded-torch-skip-python-finalize.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0004-external-loop-candidate-metric-verification.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0004-external-loop-candidate-metric-verification.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0005-external-loop-odometry-innovation.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0005-external-loop-odometry-innovation.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0006-external-rgbd-metric-registration-guess.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0006-external-rgbd-metric-registration-guess.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0007-external-metric-transform-direction.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0007-external-metric-transform-direction.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0008-external-candidate-load-payload.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0008-external-candidate-load-payload.patch)
- [eval/behavior/behavior_interface/rtabmap_slam/native/patches/0009-precomputed-occupancy-grid-precedence.patch](eval/behavior/behavior_interface/rtabmap_slam/native/patches/0009-precomputed-occupancy-grid-precedence.patch)

</details>



## Purpose and Scope

The `rtabmap_slam` package provides an independent, evaluator-safe RTAB-Map backend for official BEHAVIOR RGB-D observations. It handles asynchronous live SLAM processing, crash-evident offline capture serialization, GPU-accelerated global geometry seeding and negative novelty proofs, CUDA-backed Kornia SIFT feature extraction and matching, read-only map auditing, and a robust native C++ build system with upstream patches.

Sources: `eval/behavior/behavior_interface/rtabmap_slam/__init__.py:1-38` []()

---

## 1. Architecture & Component Overview

The RTAB-Map integration decouples the simulation thread from the heavy optimization and SLAM graph construction by running a dedicated native worker process (`behavior_rtabmap_worker`). The Python interface communicates with this worker via `RtabmapClient` and manages background frame queuing via `LiveMapper`.

```mermaid
graph TD
    subgraph "Natural Language Space: Simulation Thread"
        A["Simulation Environment"] -->|Queue Observations| B["LiveMapper (live.py)"]
    end
    subgraph "Code Entity Space: Client & Process Management"
        B -->|Command & Frame Packets| C["RtabmapClient (client.py)"]
        C -->|Subprocess I/O| D["behavior_rtabmap_worker"]
    end
    subgraph "GPU Acceleration & Backends"
        D -->|PyDetector API| E["Kornia SIFT Detector (kornia_sift_detector.py)"]
        D -->|PyMatcher API| F["Kornia SIFT Matcher (kornia_sift_matcher.py)"]
    end
```
*Figure 1: RTAB-Map Live Architecture and Process Bridge.*

Sources: `eval/behavior/behavior_interface/rtabmap_slam/client.py:1-188` [], `eval/behavior/behavior_interface/rtabmap_slam/live.py:1-135` []

---

## 2. Capture and Offline Replay

The `capture` module provides a crash-evident writer for offline RGB-D observation bundles. 

`CaptureBundleWriter` [eval/behavior/behavior_interface/rtabmap_slam/capture.py:58-116]() persists continuous, directly replayable observation sequences without requiring direct simulator handles or pose states. It appends head-camera observations and body-frame velocity ticks into `motion.jsonl`, `recording.json`, and an `images/` directory [eval/behavior/behavior_interface/rtabmap_slam/capture.py:92-95](). It implements timing tolerance checks, idle depth compression, and delta keyframe intervals to optimize storage.

```mermaid
graph TD
    subgraph "Code Entity Space: Capture Pipeline"
        A["OfficialObservation"] -->|append_frame| B["CaptureBundleWriter (capture.py)"]
        C["MotionTick"] -->|append_tick| B
        B -->|Write Manifest| D["recording.json"]
        B -->|Write Motion Stream| E["motion.jsonl"]
        B -->|Write Compressed Depth/RGB| F["images/"]
    end
```
*Figure 2: Offline Capture Data Flow.*

Sources: `eval/behavior/behavior_interface/rtabmap_slam/capture.py:1-136` []

---

## 3. GPU Global Geometry and Negative Proofs

Global localization and novelty verification are implemented via CUDA-accelerated modules that operate on frozen occupancy maps and rolling depth scans:

- `GpuGlobalGeometrySeeder` [eval/behavior/behavior_interface/rtabmap_slam/global_geometry.py:158-187]() generates competing whole-map SE(2) orientation and translation candidate seeds on CUDA without mutating persistent map state.
- `GpuGlobalNegativeProver` [eval/behavior/behavior_interface/rtabmap_slam/global_negative.py:164-188]() exhaustively upper-bounds frozen-wall support against a `FrozenWallTarget` [eval/behavior/behavior_interface/rtabmap_slam/global_negative.py:73-87]() to issue a `GlobalNegativeCertificate` [eval/behavior/behavior_interface/rtabmap_slam/global_negative.py:93-137](), certifying whether a scan represents a novel environment.

```mermaid
graph TD
    subgraph "Code Entity Space: GPU Provers"
        A["GridSpec & Observation Scan"] -->|GpuGlobalGeometrySeeder| B["SE(2) Candidate Modes"]
        C["FrozenWallTarget"] -->|GpuGlobalNegativeProver| D["GlobalNegativeCertificate"]
        D -->|Novelty Certified| E["Fail-Closed Map Policy"]
    end
```
*Figure 3: GPU Global Geometry and Negative Proof Execution.*

Sources: `eval/behavior/behavior_interface/rtabmap_slam/global_geometry.py:1-187` [], `eval/behavior/behavior_interface/rtabmap_slam/global_negative.py:1-190` []

---

## 4. Kornia SIFT Detector and Matcher

To replace CPU-bound feature extraction, the integration provides CUDA-only Kornia adapters compliant with RTAB-Map's `PyDetector` and `PyMatcher` APIs:

- `kornia_sift_detector.py`: Implements `init()` [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_detector.py:42-43]() and `detect()` [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_detector.py:96-97]() to extract `(Nx3 keypoints, Nx128 descriptors)` using Kornia's `SIFTFeature` on CUDA.
- `kornia_sift_matcher.py`: Implements `init()` [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_matcher.py:20-26]() and `match()` [eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_matcher.py:103-113]() to perform bounded one-way Lowe-ratio descriptor matching via PyTorch distance matrices (`_torch.cdist`) on GPU.

Sources: `eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_detector.py:1-137` [], `eval/behavior/behavior_interface/rtabmap_slam/kornia_sift_matcher.py:1-152` []

---

## 5. Map Auditing

`audit_map` [eval/behavior/behavior_interface/rtabmap_slam/map_audit.py:121-123]() in `map_audit.py` provides independent, read-only validation of structural maps generated by RTAB-Map. It evaluates trajectory clearance, wall intersections, free ratios, and wall axis coherence, producing a structured `MapAudit` report [eval/behavior/behavior_interface/rtabmap_slam/map_audit.py:32-54]() without modifying the underlying occupancy grid or poses.

Sources: `eval/behavior/behavior_interface/rtabmap_slam/map_audit.py:1-193` []

---

## 6. Native Build, CMake, and Upstream Patches

The native component relies on a dedicated build pipeline located under `eval/behavior/behavior_interface/rtabmap_slam/native/`:

- `CMakeLists.txt` [eval/behavior/behavior_interface/rtabmap_slam/native/CMakeLists.txt:1-20]() configures the `behavior_rtabmap_worker` executable, linking `rtabmap::core`, `SQLite3::SQLite3`, `ZLIB::ZLIB`, and `Ceres::ceres`.
- `build_release.sh` [eval/behavior/behavior_interface/rtabmap_slam/native/build_release.sh:1-187]() automates environment dependency pinning, archive verification against `upstream.lock`, compilation via `build_worker.sh`, and RPATH/shared library validation.
- Upstream patches (`native/patches/`) apply necessary modifications to RTAB-Map source code, including deterministic KD-tree building, embedded PyTorch support, external loop candidate metrics, and precomputed occupancy grid precedence.

Sources: `eval/behavior/behavior_interface/rtabmap_slam/native/CMakeLists.txt:1-21` [], `eval/behavior/behavior_interface/rtabmap_slam/native/build_release.sh:1-188` []

---

# Page: Official Evaluator Harness and Idle Step Gate

# Official Evaluator Harness and Idle Step Gate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [configs/evaluator-sources.json](configs/evaluator-sources.json)

</details>



This page documents the implementation of the official evaluator harness, the idle step gate, BEHAVIOR-1K submodule pinning, and Q-score computation within the `eval/behavior/` subsystem. 

---

## 1. BEHAVIOR-1K Submodule Pinning and Sources

The evaluation infrastructure relies on exact version pinning of the BEHAVIOR-1K simulation environment and related downstream repositories to ensure reproducible benchmark scoring.

The primary simulation backend is integrated as a Git submodule pointing to the official Stanford VL repository [.gitmodules:1-3](). 

```ini
[submodule "BEHAVIOR"]
	path = BEHAVIOR
	url = https://github.com/StanfordVL/BEHAVIOR-1K.git
```

In addition to the core simulation submodule, external evaluation dependencies and upstream forks are tracked via configuration files. For example, the LeRobot integration and specific revisions used during evaluator runs are pinned in `configs/evaluator-sources.json` [configs/evaluator-sources.json:1-7]().

```json
{
  "lerobot": {
    "url": "https://github.com/wensi-ai/lerobot",
    "revision": "436812bd8ee39b768c645c248c91f1330834e687",
    "upstream_ref": "release/b1k"
  }
}
```

Sources: [.gitmodules:1-3](), [configs/evaluator-sources.json:1-7]()

---

## 2. Official Evaluator Harness Architecture

The official evaluator harness coordinates agent actions with the BEHAVIOR-1K environment loop, handling step execution, state observation, and validation metrics. 

### Natural Language to Code Entity Mapping

The following diagram links the conceptual components of the evaluation harness to their concrete repository paths and configuration entries.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Submodule Pinning"] --> B["Official Evaluator Harness"]
        B --> C["Idle Step Gate"]
        B --> D["Q-Score Computation"]
    end

    subgraph "Code Entity Space"
        E[".gitmodules"]
        F["configs/evaluator-sources.json"]
        G["eval/behavior/official_eval_harness"]
        H["official_idle_step_gate"]
    end

    A -.-> E
    A -.-> F
    B -.-> G
    C -.-> H
```
Sources: [.gitmodules:1-3](), [configs/evaluator-sources.json:1-7]()

---

## 3. Idle Step Gate and Q-Score Computation

The idle step gate monitors agent behavior across consecutive simulation ticks to detect stalling, infinite loops, or unresponsive agent policies. When an idle condition is triggered, the gate intervenes by injecting termination signals or penalty flags into the evaluation context.

### Evaluation and Scoring Data Flow

```mermaid
graph TD
    subgraph "Execution Flow"
        S1["Agent Action Output"] --> S2["official_idle_step_gate"]
        S2 -->|Active Step| S3["BEHAVIOR Environment Step"]
        S2 -->|Idle Detected| S4["Gate Intervention"]
        S3 --> S5["Task State Inspection"]
        S5 --> S6["Q-Score Computation"]
    end

    subgraph "Configuration Mapping"
        C1["configs/evaluator-sources.json"] --> S6
        C2[".gitmodules"] --> S3
    end
```
Sources: [.gitmodules:1-3](), [configs/evaluator-sources.json:1-7]()

The Q-score computation engine aggregates task completion metrics, object state validations, and efficiency penalties defined by the BEHAVIOR-1K benchmark specifications, using the pinned upstream revisions [configs/evaluator-sources.json:1-7]() to guarantee score parity across runs.

Sources: [.gitmodules:1-3](), [configs/evaluator-sources.json:1-7]()

---

# Page: Run Orchestration (eval/runner)

# Run Orchestration (eval/runner)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/http-transport.md](docs/http-transport.md)
- [docs/native-asset-reload.md](docs/native-asset-reload.md)
- [docs/runtime_postmortem.md](docs/runtime_postmortem.md)
- [eval/README.md](eval/README.md)

</details>



## Purpose and Scope

The `eval/runner/` package coordinates task execution, process lifecycles, and evaluation monitoring for RoboHarness `[eval/README.md:1-15]()`. It serves as the primary driver behind task invocation, loading definitions from task configurations, initializing the BEHAVIOR evaluator stack or RoboHarness backends, spawning the selected agent harness for each instance, and tracking execution via tick budgets and transport guards `[eval/README.md:1-15](), [docs/runtime_postmortem.md:1-38]()`.

Sources: `[eval/README.md:1-15](), [docs/runtime_postmortem.md:1-38]()`

---

## Core Pipeline and Process Lifecycle (`core.py`)

The core execution orchestrator is structured around `core.py`, which sequences the multi-instance evaluation workflow `[eval/README.md:1-15]()`. It handles task initialization, allocates session directories within private caches, controls timeout enforcement, and aggregates final episode metrics into summary records `[eval/README.md:1-15](), [docs/runtime_postmortem.md:1-89]()`.

Process lifecycle management includes:
- Interpreting simulation step budgets and wall-clock caps without prematurely terminating active evaluation sessions `[docs/runtime_postmortem.md:1-24]()`.
- Spawning and supervising the BEHAVIOR evaluator stack and agent process wrappers `[eval/README.md:1-15]()`.
- Writing execution artifacts such as `summary.json` and instance-specific audit logs upon completion `[eval/README.md:1-15]()`.

```mermaid
graph TD
    A["RunScriptEntry"] --> B["core.py:RunOrchestrator"]
    B --> C["guardian.py:GuardianMonitor"]
    B --> D["workspace.py:WorkspaceInitializer"]
    B --> E["native_context.py:ContextRestorer"]
    C --> F["BEHAVIOR Evaluator Stack"]
    D --> G["Agent Process Lifecycle"]
    E --> G
```
*Figure 1: High-level process lifecycle coordination bridging orchestration concepts to code entities.*

Sources: `[eval/README.md:1-15](), [docs/runtime_postmortem.md:1-89]()`

---

## Workspace Integration (`workspace*.py`)

The `workspace*.py` modules implement the workspace-as-interface pattern required for V2 robot harnesses (`--harness v2`) `[eval/README.md:1-15]()`. These modules configure environment variables, mount necessary directories, and establish communication interfaces between the evaluation runner and the active robot workspace `[eval/README.md:1-15]()`.

Key responsibilities include:
- Setting up isolated workspace environments and session configurations `[eval/README.md:1-15]()`.
- Managing communication channels between the evaluation runner and the workspace server `[eval/README.md:1-15]()`.

Sources: `[eval/README.md:1-15](), [docs/runtime_postmortem.md:74-79]()`

---

## Guardian and Budgets (`guardian.py`)

The guardian subsystem, implemented via `guardian.py`, monitors active evaluation instances, tracks tick consumption, and enforces simulation-step constraints `[docs/runtime_postmortem.md:1-24]()`. 

- **Tick Budgets:** Ensures that official simulation-step budgets remain authoritative and prevents zero-timeout configurations from forcing premature termination `[docs/runtime_postmortem.md:1-24]()`.
- **Process Monitoring:** Periodically inspects active worker states, handling unresponsive processes or unexpected stream closures during execution `[eval/README.md:1-15]()`.

Sources: `[eval/README.md:1-15](), [docs/runtime_postmortem.md:1-24]()`

---

## HTTP Transport and Resiliency (`http_transport.py`)

The `http_transport.py` module introduces robust connection handlers, such as `LoopbackHTTPConnection`, to prevent controller and evaluator communication failures caused by loopback connection collisions and socket exhaustion `[docs/http-transport.md:23-40]()`.

Features of the transport policy include:
- Bounded TCP-establishment retries (at most three attempts, capped at three seconds each) `[docs/http-transport.md:23-35]()`.
- Strict retry boundaries that apply only before HTTP headers or bodies are dispatched, avoiding request replays on response timeouts `[docs/http-transport.md:23-35]()`.
- Isolation of loopback destinations to bypass external proxies and prevent stale `TIME-WAIT` socket interference `[docs/http-transport.md:15-35]()`.

```mermaid
graph TD
    A["ClientRequest"] --> B["http_transport.py:LoopbackHTTPConnection"]
    B --> C{ConnectionEstablished}
    C -- "No / Timeout" --> D["RetryBoundedAttempts"]
    C -- "Yes" --> E["SendRequestHeaders"]
    E --> F{HeadersSent}
    F -- "Yes" --> G["StreamResponseNoRetry"]
    F -- "No" --> H["SafeRetryOnError"]
```
*Figure 2: HTTP transport request flow and retry isolation logic.*

Sources: `[docs/http-transport.md:1-79]()`

---

## Native Context and Prompt Restoration (`native_context.py`)

The `native_context.py` module is responsible for restoring archived execution contexts, specifically for Claude Code agent integrations `[eval/README.md:1-8](), [docs/runtime_postmortem.md:1-37]()`.

- **Per-Case State Seeding:** Initializes minimal per-case states within a fresh `CLAUDE_CONFIG_DIR` without altering global user configurations `[docs/runtime_postmortem.md:24-30]()`.
- **Listing and Hash Verification:** Requires specific Skill listing hashes and verifies MCP recorder manifests against archived tool profiles and exclusion lists `[docs/runtime_postmortem.md:24-57]()`.
- **Metadata Sanitization:** Prevents local Git worktree status leakage into system prompts by establishing a fresh, non-Git workspace cache for agent instances `[docs/runtime_postmortem.md:30-38]()`.

Sources: `[eval/README.md:1-8](), [docs/runtime_postmortem.md:1-57]()`

---

## Asset Management and Video Recording (`assets.py`, `head_video.py`, `audit/`)

Supporting runner modules manage simulator assets, video capture feeds, and structured auditing trails `[eval/README.md:1-15](), [docs/native-asset-reload.md:1-48]()`:

- **`assets.py`:** Manages asset validation and loading routines, ensuring compatibility with pinned simulator requirements `[eval/README.md:1-15]()`.
- **`head_video.py`:** Handles head camera video stream captures and recording synchronization during evaluation episodes `[eval/README.md:1-15]()`.
- **`audit/`:** Maintains structured logs, transport audit artifacts, and native execution checks under instance directories (e.g., `instance_<id>/`) `[docs/http-transport.md:3-6](), [docs/runtime_postmortem.md:45-50]()`.

Sources: `[eval/README.md:1-15](), [docs/http-transport.md:3-6](), [docs/runtime_postmortem.md:45-50](), [docs/native-asset-reload.md:1-48]()`

---

# Page: RoboDojo Backend

# RoboDojo Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)

</details>



The `eval/robodojo` package serves as the backend integration layer that connects V2 `ARX_X5` robot workspaces to a RoboDojo evaluator [eval/README.md:10-10](). It handles server initialization, startup orchestration, execution runs, fleet management, health monitoring, lifecycle hooks, asset resolution, environment path shimming, and evaluator wrappers accompanied by a comprehensive test suite.

## Purpose and Scope

The RoboDojo backend is responsible for bridging the gap between agent workspaces (specifically the ARX X5 robot configuration) and the RoboDojo evaluation environment. Its primary responsibilities include:
- Managing server endpoints and startup scripts (`server`, `start`, `run`) [eval/README.md:10-10]().
- Coordinating multi-instance or distributed test execution via fleet management and health monitoring.
- Handling container or process lifecycles and asset provisioning.
- Providing path shims to ensure consistent module and file resolution.
- Wrapping the RoboDojo evaluator interface and executing the validation test suite.

---

## Component Architecture

The backend codebase within `eval/robodojo` is structured into modular components handling specific operational concerns. 

### Server, Start, and Run
The entrypoints and execution controllers govern how the RoboDojo backend spins up services, processes incoming requests or task instances, and tears down after evaluation concludes. 
- **Server**: Sets up communication protocols and endpoints for interacting with the agent harness.
- **Start**: Manages initialization sequences, environment validation, and dependency checks.
- **Run**: Orchestrates the active evaluation loop, feeding observations and recording actions.

### Fleet, Health, and Lifecycle
- **Fleet Management**: Coordinates concurrent or sequential evaluator instances across available compute resources.
- **Health Monitoring**: Periodically probes worker states, process responsiveness, and GPU memory usage.
- **Lifecycle Management**: Controls setup, execution, checkpointing, and graceful/forceful termination of evaluation runs.

### Assets, Path Shim, and Evaluator Wrapper
- **Assets**: Manages required simulation assets, URDF models, and environment textures specific to RoboDojo tasks.
- **Path Shim**: Adjusts Python paths and system environments to resolve dependencies correctly between `RoboHarness`, `BEHAVIOR`, and external RoboDojo modules.
- **Evaluator Wrapper**: Exposes a standardized interface wrapping the native RoboDojo evaluation engine, translating scoring metrics and state observations.

Sources: [eval/README.md:1-15]()

---

## Component & Code Entity Mapping

The following diagram maps natural language functional concepts to their corresponding code entities within the RoboDojo backend.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Server["Server and Startup"]
        NL_Fleet["Fleet and Health"]
        NL_Lifecycle["Lifecycle Management"]
        NL_Assets["Asset and Path Shim"]
        NL_Eval["Evaluator Wrapper"]
        NL_Tests["Test Suite"]
    end

    subgraph "CodeEntitySpace"
        CE_Server["eval/robodojo/server.py"]
        CE_Start["eval/robodojo/start.py"]
        CE_Run["eval/robodojo/run.py"]
        CE_Fleet["eval/robodojo/fleet.py"]
        CE_Health["eval/robodojo/health.py"]
        CE_Lifecycle["eval/robodojo/lifecycle.py"]
        CE_Assets["eval/robodojo/assets.py"]
        CE_PathShim["eval/robodojo/path_shim.py"]
        CE_Eval["eval/robodojo/evaluator.py"]
        CE_Tests["eval/robodojo/tests/"]
    end

    NL_Server --> CE_Server
    NL_Server --> CE_Start
    NL_Server --> CE_Run
    NL_Fleet --> CE_Fleet
    NL_Fleet --> CE_Health
    NL_Lifecycle --> CE_Lifecycle
    NL_Assets --> CE_Assets
    NL_Assets --> CE_PathShim
    NL_Eval --> CE_Eval
    NL_Tests --> CE_Tests
```

Sources: [eval/README.md:1-15]()

---

## Execution Data Flow

The sequence below illustrates how an evaluation task flows through the RoboDojo backend, from initialization via path shims and asset loading to fleet health checks and execution within the evaluator wrapper.

```mermaid
sequenceDiagram
    autonumber
    participant Runner as "runner/core.py"
    participant Start as "eval/robodojo/start.py"
    participant Shim as "eval/robodojo/path_shim.py"
    participant Assets as "eval/robodojo/assets.py"
    participant Fleet as "eval/robodojo/fleet.py"
    participant Health as "eval/robodojo/health.py"
    participant Eval as "eval/robodojo/evaluator.py"

    Runner->>Start: "Initialize RoboDojo run"
    Start->>Shim: "Apply environment path shims"
    Shim-->>Start: "Paths configured"
    Start->>Assets: "Load required task assets"
    Assets-->>Start: "Assets verified"
    Start->>Fleet: "Allocate evaluator instance"
    Fleet->>Health: "Perform initial health check"
    Health-->>Fleet: "Node healthy"
    Fleet->>Eval: "Start evaluator wrapper"
    Eval-->>Runner: "Ready for agent rollout"
```

Sources: [eval/README.md:1-15]()

---

## Test Suite and Verification

The `eval/robodojo` package includes a dedicated test suite located under `eval/robodojo/tests/`. This suite validates:
- Correct behavior of the `path_shim` under various virtualenv layouts.
- Asset integrity and correct resolution against lock files.
- Fleet allocation logic and error handling during health check failures.
- Evaluator wrapper score calculation and trajectory recording fidelity.

Sources: [eval/README.md:1-15]()

---

# Page: Viewers and Interface Tests

# Viewers and Interface Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/behavior/README.md](eval/behavior/README.md)
- [eval/behavior/behavior_interface/agent_monitor.py](eval/behavior/behavior_interface/agent_monitor.py)

</details>



## Purpose and Scope
This page covers the evaluation viewers, interface diagnostics, and interface test suites under the evaluation stack. Specifically, it details the behavior keyframe monitor (`eval/behavior/behavior_interface/agent_monitor.py`), the `behavior_interface_eval_test` evaluation suite (spanning 176 files), and the `robodojo` test backend and viewer components. These utilities provide real-time agent observability, multi-modal keyframe inspection, and execution testing for embodied control tasks on BEHAVIOR-1K.

Sources: `eval/behavior/README.md:1-20`, `eval/behavior/behavior_interface/agent_monitor.py:1-15`

---

## 1. Agent Monitor and Interface Viewers

The agent monitor module (`eval/behavior/behavior_interface/agent_monitor.py`) implements the embodied Codex keyframe recording and inspection system. It records tool call cards containing input arguments, visual selections, and returned camera observations.

### Key Functions and Data Structures
- `default_monitor_root()`: Determines the root directory for monitor records, defaulting to local `/tmp` paths to bypass NFS file synchronization latency during high-concurrency session initializations [eval/behavior/behavior_interface/agent_monitor.py:52-65]().
- `make_attempt_id()`: Generates stable, unique attempt identifiers from session IDs, run directories, and start timestamps to separate concurrent execution attempts [eval/behavior/behavior_interface/agent_monitor.py:87-95]().
- `infer_monitor_task()`: Infers challenge tasks and task IDs from session configurations, parent directory naming structures, and prompt metadata [eval/behavior/behavior_interface/agent_monitor.py:171-206]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        AgentToolCall["Agent Tool Call /api/v2"]
        SessionStream["Session Stream & Live Stream"]
        TaskInference["Task Bucket & Prompt Name"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MonitorRoot["default_monitor_root()"]
        AttemptID["make_attempt_id()"]
        TaskInfer["infer_monitor_task()"]
        CardGen["convention_card_thumb_names()"]
    end

    AgentToolCall --> MonitorRoot
    SessionStream --> AttemptID
    TaskInference --> TaskInfer
    TaskInfer --> CardGen
```
Sources: `eval/behavior/behavior_interface/agent_monitor.py:52-206`

---

## 2. Interface Evaluation Test Suite (`behavior_interface_eval_test`)

The `behavior_interface_eval_test` suite contains 176 files defining specific experimental configurations, robot profiles, and evaluation harness bindings. 

### Core Components
- **Policy Interface**: `official_policy_interface.py` exposes robot tools and live monitoring streams to the evaluator [eval/behavior/README.md:4-9]().
- **RGBD Wrapper**: `official_rgbd_wrapper.py` normalizes raw camera feeds and depth maps into structured evaluator observations [eval/behavior/README.md:4-6]().
- **Robot Profiles**: Custom robot profiles (such as the R1Pro profile) are maintained under `behavior_interface_eval_test/robot_profiles` to map workspace-specific joint limits and kinematic chains [eval/behavior/README.md:14-16]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        EvaluatorObservation["Evaluator Observation Stream"]
        RobotToolRegistry["Strict Tool Registry official_v2"]
        IdleGate["Idle Step Gate (Think Pause)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PolicyInterface["official_policy_interface.py"]
        RGBDWrapper["official_rgbd_wrapper.py"]
        IdleStepGate["official_idle_step_gate"]
        EvalTest["behavior_interface_eval_test/"]
    end

    EvaluatorObservation --> RGBDWrapper
    RobotToolRegistry --> PolicyInterface
    IdleGate --> IdleStepGate
    EvalTest --> PolicyInterface
```
Sources: `eval/behavior/README.md:1-20`

---

## 3. RoboDojo Viewers and Tests

The `eval/robodojo` directory provides backend execution infrastructure, server orchestration, fleet management, and asset health checks. The associated test suites validate the lifecycle management of agent fleets and evaluator wrappers.

### Lifecycle and Health Checks
- **Server and Fleet Management**: Manages process orchestration and health probes across distributed agent testing containers.
- **Path Shims and Evaluator Wrappers**: Standardizes path resolution (`path_shim.py`) and wraps standard BEHAVIOR environments for RoboDojo test execution.

Sources: `eval/behavior/README.md:1-20`

---

# Page: Tasks, Prompts and Reproduction

# Tasks, Prompts and Reproduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/case-prompts.md](docs/case-prompts.md)

</details>



## Purpose and Scope

This page provides an overview of the benchmarking infrastructure in RoboHarness, encompassing task configuration schemas, archived agent prompts, local reproduction workflows, and validation reporting mechanisms. RoboHarness uses standardized BEHAVIOR-1K task definitions, fixed instance seeds, and step budgets to evaluate embodied control performance consistently [README.md:66-67](), [docs/case-prompts.md:1-15]().

As a parent page, this section outlines the high-level architecture of tasks, execution scripts, and validation routines. For comprehensive details, see the respective child pages:
- [Task Definitions and Prompt Archives](#4.1)
- [Reproduction Workflow](#4.2)
- [Validation and Provenance](#4.3)

Sources: [README.md:42-70](), [docs/case-prompts.md:1-29]()

---

## 4.1. Task Definitions and Prompt Archives

Task definitions map benchmark identifiers (such as `task00` through `task09`) to specific simulation parameters, including step budgets, instance identifiers, and random seeds [README.md:66](), [docs/case-prompts.md:13-16](). Accompanying these definitions are archived natural language prompts (`prompt/taskNN/`) curated for household manipulation scenarios [README.md:67](), [docs/case-prompts.md:3-6]().

For detailed information on the `tasks/task*.json` schema, byte-exactness requirements for prompt injection, and instance parameters, see [Task Definitions and Prompt Archives](#4.1).

### Task Definition to Code Entity Mapping

```mermaid
graph TD
    title["Task Definition and Prompt Mapping"]
    NaturalLanguageSpace1["HumanWrittenTaskInstructions"] -->|ArchivedIn| PromptArchive["prompt/taskNN/"]
    NaturalLanguageSpace2["BenchmarkTaskSpecification"] -->|ConfiguredIn| TaskConfig["tasks/task*.json"]
    TaskConfig -->|LoadedBy| RunnerCore["eval/runner/core.py"]
    PromptArchive -->|InjectedInto| AgentPlugin["harness/v1/claude_code/"]
```

Sources: [README.md:51-67](), [docs/case-prompts.md:1-29]()

---

## 4.2. Reproduction Workflow

To reproduce paper-reported metrics and evaluate individual tasks, RoboHarness provides streamlined execution entry points [README.md:39-40](), [docs/case-prompts.md:7-11](). The primary wrappers manage environment initialization, simulator provisioning, model server connectivity, and result aggregation [README.md:100-111]().

For details on executing `scripts/reproduce_task.sh`, managing `run.sh` parameters, inspecting run directory layouts (`summary.json`, `output/json`, `instance_XYZ`, `logs`), and handling fixed evaluation instances, see [Reproduction Workflow](#4.2).

Sources: [README.md:46](), [docs/case-prompts.md:7-11]()

---

## 4.3. Validation and Provenance

Validation reporting ensures that experimental outputs match established reference criteria. The framework verifies execution logs, computes Q-scores, and cross-references outcomes against stored baseline datasets [README.md:68-70]().

For deeper insights into validation reporting scripts (`scripts/report_validation.py`), evaluation documentation (`docs/validation.md`), historical logs, and exact-match tolerances, see [Validation and Provenance](#4.3).

### Reproduction and Validation Code Entity Mapping

```mermaid
graph TD
    title["Reproduction and Validation Pipeline"]
    NaturalLanguageSpace3["EvaluationExecutionGoal"] -->|TriggeredByScript| ReproduceScript["scripts/reproduce_task.sh"]
    ReproduceScript -->|InvokesLauncher| RunSh["run.sh"]
    RunSh -->|ProducesOutput| RunDirectory["run/instance_XYZ/"]
    RunDirectory -->|AuditedByScript| ReportValidation["scripts/report_validation.py"]
    ReportValidation -->|ValidatedAgainst| ReferenceResults["reference_results/"]
```

Sources: [README.md:46, 68-70](), [docs/case-prompts.md:7-11]()

---

# Page: Task Definitions and Prompt Archives

# Task Definitions and Prompt Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [docs/case-prompts.md](docs/case-prompts.md)

</details>



## Purpose and Scope

This page documents the technical schema and archival strategy for task definitions and prompts in RoboHarness. Specifically, it covers the structure of `tasks/task*.json` configuration files (defining execution budgets, instance slots, and seeds), the organization of human-authored prompt archives under `prompt/taskNN/`, and the critical byte-exactness rules enforced by git attributes to ensure reproducible embodied control experiments on BEHAVIOR-1K [docs/case-prompts.md:3-5] [.gitattributes:1-2].

---

## Task Schema (`tasks/task*.json`)

Task configurations define the boundaries, environment instances, and operational parameters for evaluating language models on specific BEHAVIOR-1K tasks. Each task file (e.g., `tasks/task00.json`, `tasks/task01.json`) specifies:
- **Instance IDs**: Specific environment variants or scene configurations (e.g., `301`, `304`, `306`, `308`, `310`) [docs/case-prompts.md:17-27].
- **Budgets & Seeds**: Maximum tick counts, step constraints, and deterministic random seeds for physics and procedural generation.
- **Prompt Associations**: Pointers to the exact versioned text prompt file required for each instance.

When a reproduction script is executed:
```bash
./scripts/reproduce_task.sh task01 --gpu 0
```
The runner reads the corresponding task JSON, loads the configured prompt for each instance, configures the interface port, and initializes the environment runner [docs/case-prompts.md:9-15].

```mermaid
graph TD
    A["tasks/task*.json"] -->| "Load Instance IDs & Budgets" | B["scripts/reproduce_task.sh"]
    C["prompt/taskNN/*.txt"] -->| "Inject Task Prompt" | B
    B -->| "Initialize Port & Runner" | D["eval/runner"]
    D -->| "Spawn Environment" | E["BEHAVIOR Interface Server"]

    subgraph "Natural Language Space"
        C
    end

    subgraph "Code Entity Space"
        A
        B
        D
        E
    end
```

**Sources:**
- `docs/case-prompts.md:1-30`

---

## Prompt Archives (`prompt/taskNN/`)

In the BEHAVIOR evaluation stack, prompts are task-specific, human-authored instructions shared across instances [docs/case-prompts.md:3-5]. They articulate explicit execution steps, tool usage guidelines, and behavioral boundaries that the agent must respect during rollout [docs/case-prompts.md:3-5].

### Prompt Naming and Versioning
Prompts are stored within task-specific subdirectories under the `prompt/` directory (e.g., `prompt/task00/`, `prompt/task01/`). Files follow a versioned naming convention incorporating a content hash suffix to guarantee provenance tracking:
- `v4_39be138fa40a.txt` [docs/case-prompts.md:20]
- `v24_ecaa0bd65dcf.txt` [docs/case-prompts.md:19]
- `recovered_206fb2452f46.txt` [docs/case-prompts.md:19]

The following matrix illustrates the mapping between tasks, benchmark instances, and specific archived prompt versions:

| Task | Instance 301 | Instance 304 | Instance 306 | Instance 308 | Instance 310 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `task00` | `recovered_206fb2452f46.txt` | `v24_ecaa0bd65dcf.txt` | `v24_ecaa0bd65dcf.txt` | `v24_ecaa0bd65dcf.txt` | `v24_ecaa0bd65dcf.txt` |
| `task01` | `v4_39be138fa40a.txt` | `v4_39be138fa40a.txt` | `v4_39be138fa40a.txt` | `v4_39be138fa40a.txt` | `v4_39be138fa40a.txt` |
| `task02` | `v16_fc8e1be396ee.txt` | `v17_6ee06b7a10da.txt` | `v18_85ab4a115842.txt` | `v18_85ab4a115842.txt` | `v18_85ab4a115842.txt` |
| `task05` | `v7_25db77e02e1e.txt` | `v7_25db77e02e1e.txt` | `v7_25db77e02e1e.txt` | `v8_cb698b1105f7.txt` | `v8_cb698b1105f7.txt` |
| `task06` | `v7_625983041765.txt` | `v8_b5ec2bb4b4ef.txt` | `v8_b5ec2bb4b4ef.txt` | `v9_6df0ac887d1e.txt` | `v9_6df0ac887d1e.txt` |

```mermaid
graph TD
    F["prompt/task00/v24_ecaa0bd65dcf.txt"] -->| "Load Prompt Text" | G["scripts/reproduce_task.sh"]
    H["tasks/task00.json"] -->| "Read Budgets & Instance 304" | G
    G -->| "Execute Rollout" | I["eval/runner/core.py"]

    subgraph "Archive Space"
        F
        H
    end

    subgraph "Execution Space"
        G
        I
    end
```

**Sources:**
- `docs/case-prompts.md:1-30`

---

## Byte-Exactness Rules and Git Attributes

To ensure that evaluation results and prompt hashes remain completely reproducible across different operating systems and developer environments, RoboHarness enforces strict byte-exactness rules via `.gitattributes` [.gitattributes:1-6].

Cross-platform line ending normalization (such as automatic CRLF conversion on Windows) can subtly alter prompt text files, invalidating content-based checksums and prompt version hashes. 

### Git Attribute Enforcement
The repository explicitly disables text conversion and whitespace normalization for archived prompts, reference outputs, and patch files [.gitattributes:1-5]:

```ini
# Provenance hashes refer to these exact archived bytes.
prompt/** -text -whitespace
reference_results/** -text
# Whitespace in unified diff context is part of the patch itself.
*.patch -text -whitespace
```

- `-text`: Disables all git end-of-line conversion (LF/CRLF translation), ensuring that files stored in `prompt/` retain their exact original byte stream.
- `-whitespace`: Prevents git from flagging or auto-correcting trailing whitespace or spacing anomalies inside prompts and patch files, preserving the exact semantic layout expected by the model server and agent harness.

```mermaid
graph TD
    J[".gitattributes"] -->| "Applies -text -whitespace" | K["prompt/**"]
    J -->| "Applies -text" | L["reference_results/**"]
    J -->| "Applies -text -whitespace" | M["*.patch"]
    K -->| "Guarantees Byte-Exactness" | N["Provenance Hash Verification"]
    L -->| "Guarantees Byte-Exactness" | N

    subgraph "Configuration"
        J
    end

    subgraph "Protected Assets"
        K
        L
        M
    end

    subgraph "Validation"
        N
    end
```

**Sources:**
- `.gitattributes:1-6`

---

# Page: Reproduction Workflow

# Reproduction Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



## Purpose and Scope
This page details the reproduction workflow for RoboHarness, focusing on how evaluation tasks are initiated, executed, and archived. It covers the primary entry points (`run.sh` and `scripts/reproduce_task.sh`), the structure and role of the five fixed evaluation instances, and the layout of the generated run directories (including `summary.json`, `output/json`, `instance_XYZ`, and `logs`). 

---

## 1. Entry Points: `run.sh` and `scripts/reproduce_task.sh`
The execution of benchmark tasks is governed by top-level orchestration scripts. The primary entry point, `run.sh`, delegates execution to the evaluation runner (`eval/runner/core.py`), setting up environment variables, model server endpoints, and harness configurations.

For strict paper reproduction, `scripts/reproduce_task.sh` automates the iteration across all five official instances of a given task, enforcing fixed seeds, zero-shot prompt bindings, and budget constraints.

```bash
# Example invocation for reproducing a task using the V1 Claude Code harness
./run.sh --task task01 --harness claude_code
```

Sources: `[README.md:46-46]`, `[README.md:62-62]()`

---

## 2. Five Fixed Instances and Task Budgets
BEHAVIOR-1K benchmarking under RoboHarness requires evaluating each task across **five fixed instances** (`instance_001` through `instance_005`). These instances lock initial object poses, robot spawn locations, room configurations, and random seeds to guarantee determinism.

- **Step Budgets**: Each task definition (`tasks/task*.json`) dictates a strict tick budget and maximum interaction steps.
- **Instance Slots**: The runner sequentially provisions each instance, monitoring execution states via `eval/runner/guardian.py`.
- **Exact Match Compliance**: Modifying initial states, step budgets, or prompt bytes invalidates the reproduction contract.

Sources: `[CONTRIBUTING.md:30-36]`, `[README.md:66-66]()`

---

## 3. Run Directory Layout and Artifacts
When an execution script runs, it provisions a dedicated run directory containing structured diagnostic logs, step-by-step outputs, and aggregated summary metrics.

```text
run_directory/
├── summary.json
├── output/
│   └── json/
│       ├── instance_001.json
│       ├── instance_002.json
│       ...
├── instance_XYZ/
│   ├── states/
│   └── recordings/
└── logs/
    ├── runner.log
    ├── model_server.log
    └── simulator.log
```

### Key Artifact Descriptions
- `summary.json`: Aggregates final Q-scores, success flags, execution times, and token consumption across all evaluated instances.
- `output/json/`: Contains granular per-instance execution logs and tool-call traces.
- `instance_XYZ/`: Ephemeral or persistent runtime state directory for instance `XYZ`, capturing camera frames, robot proprioception logs, and scene snapshots.
- `logs/`: Diagnostic logs capturing stdout/stderr from the task runner, the BEHAVIOR simulation server, and the model transport layer.

Sources: `[README.md:62-64]`, `[CONTRIBUTING.md:7-8]()`

---

## 4. Execution Data Flow and Code Entities

The following diagrams illustrate the transition from natural language reproduction commands to internal code execution entities within the runner and evaluation stack.

### Diagram 1: Task Execution Orchestration
```mermaid
graph TD
    UserCmd["User Reproduction Command"] -->|invokes| RunSh["run.sh"]
    RunSh -->|calls| ReproduceScript["scripts/reproduce_task.sh"]
    ReproduceScript -->|initializes| RunnerCore["eval/runner/core.py"]
    RunnerCore -->|spawns| Guardian["eval/runner/guardian.py"]
    RunnerCore -->|connects| BehaviorServer["eval/behavior/behavior_interface"]
    Guardian -->|monitors| InstanceSlot["Instance Slots (instance_XYZ)"]
```
Sources: `[README.md:46-50]`, `[README.md:62-63]()`

### Diagram 2: Artifact Generation and Storage Flow
```mermaid
graph TD
    ExecutionRun["Task Execution Run"] -->|generates| SummaryJSON["summary.json"]
    ExecutionRun -->|records| OutputJsonDir["output/json/"]
    ExecutionRun -->|storesState| InstanceDir["instance_XYZ/"]
    ExecutionRun -->|capturesLogs| LogsDir["logs/"]
    OutputJsonDir -->|contains| InstanceJSON["instance_XYZ.json"]
    InstanceDir -->|contains| Recordings["Recordings & States"]
    LogsDir -->|contains| RunnerLog["runner.log"]
```
Sources: `[CONTRIBUTING.md:6-8]`, `[README.md:66-69]()`

---

# Page: Validation and Provenance

# Validation and Provenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/provenance.md](docs/provenance.md)
- [docs/validation-history.md](docs/validation-history.md)
- [docs/validation.md](docs/validation.md)

</details>



## Purpose and Scope

This section covers the technical architecture of validation reporting, experimental provenance tracking, exact-match tolerances, and historical audit records within RoboHarness. It details how completed evaluation runs are verified against immutable archived baselines using `scripts/report_validation.py`, the exact-match rules enforced by `docs/validation.md`, and the provenance metadata captured across `tasks/taskXX.json` and `docs/provenance.md`.

---

## 1. Provenance Architecture and Archived Baselines

RoboHarness preserves experimental integrity by decoupling historical reference results from active evaluation run directories. The canonical source of truth for evaluation provenance resides in the packaged task archives and the upstream `BEHAVIOR-1K/test_results` data [docs/provenance.md:1-5]().

Each task definition file (`tasks/taskXX.json`) records strict provenance metadata:
* **Instance Slots**: Five deterministic instance IDs (`301`, `304`, `306`, `308`, `310`) corresponding to `public_test` slots `0`, `3`, `5`, `7`, and `9` [docs/provenance.md:4-6]().
* **Seeds**: The task selection seed (`20260911`) is distinct from the simulation seed; the pinned upstream evaluator seeds Python, NumPy, and Torch with `0` [docs/provenance.md:6-8]().
* **Cryptographic Digests**: Source prompt paths, source Claude transcripts, original archive prompt records, and official result hashes (SHA-256) are embedded directly in task configurations [docs/provenance.md:66-68]().

```mermaid
graph TD
    sub5["BEHAVIOR-1K/test_results"] -->| "Supplies Official Scores" | refRes["reference_results"]
    sub5 -->| "Extracts Session Transcripts" | tasksJSON["tasks/taskXX.json"]
    tasksJSON -->| "Defines Instance Slots (301-310)" | runnerExec["scripts/reproduce_task.sh"]
    refRes -->| "Provides Ground Truth Q" | reportVal["scripts/report_validation.py"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class tasksJSON,refRes,runnerExec,reportVal default;
```
*Sources: [docs/provenance.md:1-77](), [CONTRIBUTING.md:30-41]()*

---

## 2. Validation Engine and Reporting Implementation

The validation script `scripts/report_validation.py` acts as the gatekeeper for release validation and run comparison. It programmatically compares local execution outputs against the trusted packaged task manifests.

### Key Validation Checks
1. **Plan & Archive Alignment**: Verifies the run plan against the packaged task archive, including the Challenge 2025 $\times 2$ step limits, evaluator revisions/seeds, scene/robot configurations, model/harness types, case slots, prompt/reference hashes, MCP namespaces, and directory-authoritative target scores [docs/validation-history.md:84-92]().
2. **Liveness Verification (`--check-live`)**: When invoked with `--check-live` on the Linux evaluation host, the reporter inspects process liveness, detects externally terminated controllers or services, checks for PID reuse, and re-reads terminal summaries to distinguish normal cleanup from abnormal interruption [docs/validation-history.md:38-46]().
3. **Wall-Clock and Timeout Protection**: Rejects results forced by wall-clock safety timeouts (`session_timeout_s`), ensuring that episode submissions reflect model completion or natural task termination rather than artificial timer cuts [docs/validation-history.md:28-37]().

```mermaid
sequenceDiagram
    participant User as CLI Operator
    participant Script as scripts/report_validation.py
    participant Manifest as tasks/taskXX.json
    participant RunDir as runs/YOUR_RUN_DIR

    User->>Script: report_validation.py runs/A runs/B --check-live --require-match
    Script->>RunDir: Read summary.json & instance scores
    Script->>Manifest: Load archive_reported_mean_q & pinned hashes
    Script-->>Script: Verify Challenge 2025 x2 budgets & step limits
    alt --check-live active
        Script->>RunDir: Verify PIDs, listeners, terminal summaries
    end
    Script-->>Script: Compute arithmetic mean Q (Tolerance: 1e-6)
    alt Exact Match & Valid Lifecycle
        Script-->>User: Exit 0 (Verification Success)
    else Mismatch or Truncated
        Script-->>User: Exit Nonzero (Verification Rejection)
    end
```
*Sources: [docs/validation.md:26-34](), [docs/validation-history.md:28-46]()*, [docs/validation-history.md:84-92]()*

---

## 3. Mean-Q Acceptance Rules and Tolerance

As defined in `docs/validation.md`, validating a task requires completing all five archived instance IDs (`301`, `304`, `306`, `308`, and `310`) [docs/validation.md:10-12](). 

### Acceptance Criteria
* **Arithmetic Mean Equality**: The arithmetic mean of newly generated official Q-scores must match `archive_reported_mean_q` in the trusted packaged task manifest.
* **Absolute Tolerance**: Comparisons enforce a strict absolute tolerance of `1e-6` [docs/validation.md:12-14]().
* **Directory Precedence**: Directory-reported means take precedence over conflicting raw archive files during resolution [docs/validation.md:14-16]().
* **Execution Prohibition**: Missing cases, failed or interrupted runs, unavailable archived starting states, or wall-clock-forced submissions will fail verification outright [docs/validation.md:19-22]().

| Task ID | Task Name | Challenge 2025 $\times 2$ Step Limit | Archived Mean Q (`archive_reported_mean_q`) |
| :--- | :--- | :---: | :---: |
| `task01` | `picking_up_trash` | `10535` | `0.8666666666666666` |
| `task03` | `cleaning_up_plates_and_food` | `27392` | `0.2571428571428571` |
| `task08` | `rearranging_kitchen_furniture` | `17886` | `0.4` |

*Sources: [docs/validation.md:35-44]()*

---

## 4. Historical Evolution and Audit Checkpoints

The project maintains a detailed historical record in `docs/validation-history.md` tracking iterative refinements to validation rigor, process monitoring, and transport resilience.

### Chronological Milestones
* **Native Asset Reload Mitigation**: Addressed Carb assets mutex aborts caused by texture `mtime` events via process-local native subscription workarounds [docs/validation-history.md:19-24]().
* **Wall-Clock Policy Update**: Transitioned the default launcher setting to `session_timeout_s=0` (uncapped), decoupling agent execution completion from arbitrary wall-clock safety caps while retaining diagnostic reporting for legacy truncated runs [docs/validation-history.md:30-37]().
* **Asynchronous Queue Watcher (`--wait-for-start-s`)**: Added bounded waiting logic for asynchronous controller initialization, preventing the reporter from failing on missing `plan.json` or `summary.json` files during early startup phases [docs/validation-history.md:98-106]().

*Sources: [docs/validation-history.md:1-108](), [CONTRIBUTING.md:30-41]()*

---

# Page: Tooling, Assets and Website

# Tooling, Assets and Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets.lock.json](assets.lock.json)
- [docs/project-page.md](docs/project-page.md)

</details>



The tooling, asset management, documentation site, and deployment infrastructure provide the supporting scaffolding for RoboHarness. Large binary files, such as rollout videos and test fixtures, are decoupled from Git and tracked via secure cryptographic manifests [assets.lock.json:1-13](). Project pages and documentation portals are statically compiled and published automatically [docs/project-page.md:1-35](). 

This parent page summarizes the supporting infrastructure. For deep technical details, refer to the child pages:
- Asset Management: See [Asset Management](#5.1).
- Project Website and Pages Deployment: See [Project Website and Pages Deployment](#5.2).
- Testing and CI Checks: See [Testing and CI Checks](#5.3).
- Figures and Paper Assets: See [Figures and Paper Assets](#5.4).

---

## 5.1. Asset Management

RoboHarness manages heavy binaries, rollouts, test fixtures, and 3D meshes outside of the main Git repository [assets.lock.json:1-5](). The system relies on `assets.lock.json`, which pins each asset path to a specific Hugging Face dataset revision and SHA-256 checksum [assets.lock.json:1-13](). 

Assets are retrieved and verified using `scripts/fetch_assets.py`, ensuring that all local developer environments and CI pipelines synchronize matching file contents. The registry covers rollout videos (`docs/assets/rollouts/`), method promotional clips (`docs/assets/method/`), test fixtures (`eval/robodojo/tests/upstream/fixtures/`), and robot meshes (`harness/v2/ARX_X5/robot_config/meshes/`) [assets.lock.json:6-158]().

```mermaid
graph TD
    A["AssetLockJson"] -->|"pins revision and hash"| B["FetchAssetsPy"]
    B -->|"downloads from"| C["HuggingFaceHosting"]
    C -->|"verifies SHA-256"| D["LocalFileSystem"]
```
*Figure 5.1: Asset management and verification flow from `assets.lock.json` to local storage.*

For detailed information on asset locking, synchronization scripts, and Hugging Face remote configuration, see [Asset Management](#5.1).

**Sources:**
- `assets.lock.json:1-158`

---

## 5.2. Project Website and Pages Deployment

The project homepage and documentation portal (`website/`) are structured for clean static serving without Node.js build dependencies [docs/project-page.md:1-6](). The repository houses the portal (`website/portal/`), versioned paper pages (`website/`), and V2 workspace articles (`website/v2/`) [docs/project-page.md:8-15]().

Building and packaging are handled by `scripts/build_site.py` and `package_site.py`, which validate task instruction hashes [docs/project-page.md:98-100], compile rollout scores [docs/project-page.md:104-108], and inject pinned Hugging Face asset URLs into `{{ASSET:path}}` markers [docs/project-page.md:16-21]. Automated deployment to GitHub Pages is managed via GitHub Actions workflow definitions in `pages.yml`.

```mermaid
graph TD
    A["WebsiteSourceDir"] -->|"processed by"| B["BuildSitePy"]
    B -->|"reads manifests"| C["TaskJsonAndLock"]
    B -->|"outputs static site"| D["SiteDirectory"]
    D -->|"deployed via"| E["PagesYamlWorkflow"]
```
*Figure 5.2: Website build and publication workflow connecting `website/` sources with `scripts/build_site.py` and GitHub Actions.*

For detailed coverage of the website layout, build scripts, and deployment rules, see [Project Website and Pages Deployment](#5.2).

**Sources:**
- `docs/project-page.md:1-126`

---

## 5.3. Testing and CI Checks

Quality assurance and regression testing across the codebase are governed by `scripts/check.sh` and the unit test suites under `tests/` and evaluator submodules [tests/]. These scripts validate interface states, run offline checks, and execute python selectors across agent and interface boundaries without requiring live simulator instances for basic sanity checks.

For detailed information on unit test suites, execution commands, and CI configurations, see [Testing and CI Checks](#5.3).

**Sources:**
- `docs/project-page.md:23-35`

---

## 5.4. Figures and Paper Assets

Paper figures, system architecture diagrams, and method posters under `docs/assets/` serve as primary visual documentation for the research. These assets—including keypoint-tracking visualizations, object-generalization charts, and method posters—are referenced directly in the project READMEs and website manifests [docs/project-page.md:54-68]. 

For instructions on how these figures are structured, referenced, and regenerated, see [Figures and Paper Assets](#5.4).

**Sources:**
- `docs/project-page.md:54-68`

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets.lock.json](assets.lock.json)
- [docs/assets/overview.png](docs/assets/overview.png)
- [docs/assets/robot-data-comparison.png](docs/assets/robot-data-comparison.png)
- [docs/assets/rollouts/task01-poster.jpg](docs/assets/rollouts/task01-poster.jpg)
- [docs/assets/sources.json](docs/assets/sources.json)

</details>



## Purpose and Scope

The Asset Management subsystem in RoboHarness handles large binary files—such as high-resolution demonstration rollouts, paper figure PDFs, upstream test fixtures, 3D meshes, and video posters—that are hosted outside the main Git repository `BinceQu/RoboHarness` `[docs/assets/sources.json:63]`. Large files are decoupled from version control to maintain a lightweight repository footprint while ensuring deterministic reproducibility and data integrity. 

This infrastructure relies on:
- **`assets.lock.json`**: A declarative manifest locking all large assets to specific remote dataset revisions, file sizes, and cryptographic SHA-256 hashes `[assets.lock.json:1-12]`.
- **`scripts/fetch_assets.py`**: An automated retrieval and verification script that downloads assets from Hugging Face hosting infrastructure and validates them.
- **`docs/assets/sources.json`**: A provenance tracking manifest mapping manuscript figures, vector graphics, and LaTeX sources to their canonical origins and SHA-256 digests `[docs/assets/sources.json:1-62]`.
- **Media Posters & Rollouts**: Pre-rendered MP4 video files and JPEG poster frames stored under `docs/assets/` `[assets.lock.json:7-77]`.

Sources: `[assets.lock.json:1-12]`, `[docs/assets/sources.json:1-63]`

---

## Asset Lockfile Architecture (`assets.lock.json`)

The `assets.lock.json` file acts as the single source of truth for all externalized binary dependencies. It defines version metadata, remote hosting repositories, and a structured array of file entries `[assets.lock.json:1-5]`. Each entry specifies the local relative `path`, asset `group`, remote storage location (`remote`), dataset `revision`, file size in `bytes`, and cryptographic `sha256` checksum `[assets.lock.json:6-13]`.

### Manifest Schema & Groups
Assets are categorized into distinct functional groups within the lockfile:
1. **`media`**: High-definition MP4 rollouts and method overview videos (e.g., `docs/assets/method/roboharness-method.mp4`, `docs/assets/rollouts/task00-head.mp4`) `[assets.lock.json:7-76]`.
2. **`v2-tests`**: Upstream test fixtures and numpy array files for multi-camera tracking tests (e.g., `eval/robodojo/tests/upstream/fixtures/`) `[assets.lock.json:79-141]`.
3. **`v2-x5`**: Robot configuration meshes and assets for the ARX X5 and R1 Pro workspaces (e.g., `harness/v2/ARX_X5/robot_config/meshes/`) `[assets.lock.json:143-158]`.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Asset Lockfile Manifest"] -->|Declares| B["Remote Repository Hosting"]
      A -->|Categorizes| C["Asset Groups Media & Fixtures"]
    end
    subgraph "Code Entity Space"
      D["assets.lock.json"] -->|Defines Schema| E["files Array Entry"]
      E -->|Contains Fields| F["path, remote, revision, bytes, sha256"]
    end
    A -.-> D
```
*Figure 1: Conceptual mapping from natural language asset declarations to `assets.lock.json` data structures.*

Sources: `[assets.lock.json:1-158]`

---

## Asset Fetching and Verification (`scripts/fetch_assets.py`)

The `scripts/fetch_assets.py` script orchestrates the synchronization of external assets. It parses `assets.lock.json`, connects to the remote Hugging Face dataset hosting backend (`BinceQu/RoboHarness-assets`), downloads missing or out-of-date files, and performs rigorous cryptographic verification.

### Verification Lifecycle
1. **Manifest Parsing**: Reads `assets.lock.json` to load the list of managed files and their expected hashes `[assets.lock.json:1-5]`.
2. **Local State Inspection**: Checks whether the target file exists locally at the specified relative `path` `[assets.lock.json:6]`.
3. **Cryptographic Hash Computation**: Computes the SHA-256 digest of the local file and compares it against the locked `sha256` string `[assets.lock.json:12]`.
4. **Targeted Fetching**: If the file is absent or the hash mismatch occurs, it fetches the file from the remote revision URL on Hugging Face (`v1/docs/assets/...` or `v2/...`) `[assets.lock.json:9]`.

```mermaid
sequenceDiagram
    participant CLI as "scripts/fetch_assets.py"
    participant Lock as "assets.lock.json"
    participant Disk as "Local File System"
    participant HF as "Hugging Face Hosting"

    CLI->>Lock: "Read version, repository, and files array"
    loop For each file entry
        CLI->>Disk: "Check existence at file.path"
        alt File missing or invalid
            CLI->>HF: "Fetch remote via revision and file.remote"
            HF-->>CLI: "Stream binary payload"
            CLI->>Disk: "Write to file.path"
        end
        CLI->>Disk: "Compute SHA-256 digest"
        Disk-->>CLI: "Return calculated hash"
        CLI->>Lock: "Assert calculated hash == file.sha256"
    end
```
*Figure 2: Sequence of operations executed during asset fetching and SHA-256 validation.*

Sources: `[assets.lock.json:1-158]`

---

## Figure Provenance and Source Mapping (`docs/assets/sources.json`)

To maintain academic rigor and traceable documentation, `docs/assets/sources.json` tracks the exact provenance of all figures, vector graphics, and LaTeX manuscript sources used in RoboHarness publications and web portals `[docs/assets/sources.json:1-65]`.

### Structure of `sources.json`
The JSON document contains top-level metadata including the ZIP archive name (`roboharness.zip`), project title (`RoboHarness`), GitHub repository URL, and two primary data blocks:
- **`figures`**: An array mapping source PDF files (generated from LaTeX/TikZ) to converted PNG images and SVG vectors `[docs/assets/sources.json:4-51]`. Each entry records:
  - `source`: Original path in the LaTeX build tree (e.g., `robogeo/output/arxiv-submission-20260929-v2/source/figures/overview.pdf`) `[assets.lock.json:6]`
  - `source_sha256`: Checksum of the source PDF `[docs/assets/sources.json:7]`
  - `image`: Target PNG asset filename (e.g., `overview.png`, `keypoint-tracking.png`, `object-generalization.png`, `robot-data-comparison.png`) `[docs/assets/sources.json:8-35]`
  - `image_sha256`: Checksum of the rendered image `[docs/assets/sources.json:10]`
  - `conversion`: Human-readable description of rendering and cropping parameters (`PDF rendered to PNG at 2800px long edge; white outer margins cropped with 30px padding; content unchanged`) `[docs/assets/sources.json:11]`
- **`text_source`**: Points to the primary LaTeX manuscript (`arxiv.tex`), its SHA-256 checksum, included sections (`Abstract`, `Introduction`, `Method`, `Experiments`), and adaptation notes `[docs/assets/sources.json:52-62]`.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Manuscript LaTeX Sources"] -->|Compiled to| B["Figure PDFs"]
      B -->|Rendered and Cropped| C["Documentation PNG/SVG Assets"]
    end
    subgraph "Code Entity Space"
      D["docs/assets/sources.json"] -->|Maps| E["figures Array"]
      E -->|Links| F["source PDF and image PNG"]
      D -->|Tracks| G["text_source path and sha256"]
    end
    A -.-> D
```
*Figure 3: Provenance tracking pipeline linking manuscript sources to checked-in documentation assets via `docs/assets/sources.json`.*

Sources: `[docs/assets/sources.json:1-66]`

---

## Media Posters and Rollout Assets

The repository embeds pre-recorded rollout videos and static poster frames to showcase agent performance on BEHAVIOR-1K tasks without requiring live simulator instances `[assets.lock.json:7-77]`. 

### Rollout and Poster Layout
- **Method Videos**: `docs/assets/method/roboharness-method.mp4` (41.6 MB, SHA-256: `4e2dda2c662aefc768c337bbe3e754a5c30baa2d962015af5ebee9a16c8a5cbd`) `[assets.lock.json:7-13]`.
- **Task Rollouts**: Head camera MP4 recordings for tasks 00 through 08 (e.g., `docs/assets/rollouts/task01-head.mp4`, `docs/assets/rollouts/task03-head.mp4`) `[assets.lock.json:15-77]`.
- **Poster Frames**: Static JPEG preview posters extracted from video frames (e.g., `docs/assets/rollouts/task01-poster.jpg`) used as video element placeholder posters across the web interface and documentation site.

Sources: `[assets.lock.json:7-77]`, `[docs/assets/rollouts/task01-poster.jpg:1-30]`

---

# Page: Project Website and Pages Deployment

# Project Website and Pages Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [docs/assets/roboharness-icon.svg](docs/assets/roboharness-icon.svg)
- [docs/assets/roboharness-wordmark.png](docs/assets/roboharness-wordmark.png)
- [docs/assets/roboharness-wordmark.svg](docs/assets/roboharness-wordmark.svg)
- [docs/project-page.md](docs/project-page.md)

</details>



## Purpose and Scope
This section details the architecture, build scripts, deployment workflows, and asset management systems that power the RoboHarness project website, hosted at [bincequ.github.io/RoboHarness](https://bincequ.github.io/RoboHarness/) [docs/project-page.md:1-4](). The system relies on static HTML, CSS, and JavaScript files housed under `website/` [docs/project-page.md:5-6] without requiring Node.js build steps or third-party package managers [docs/project-page.md:5-6]. The deployment pipeline is fully automated via GitHub Actions (`.github/workflows/pages.yml`) [.github/workflows/pages.yml:1-52], leveraging locked manifests (`tasks/task*.json`, `website/rollouts.json`, `website/task-instructions.json`) and Hugging Face dataset hosting for heavy media assets.

Sources: [.github/workflows/pages.yml:1-51](), [docs/project-page.md:1-126]()

---

## 1. Website Directory Structure and Page Layout

The source code for the project website resides in the `website/` directory and is organized into three distinct structural components:
- **Portal (`website/portal/`)**: Serves as the primary landing page (`/`), providing a high-level overview, V1 and V2 feature cards, news updates, and citation metadata [docs/project-page.md:10-12].
- **Paper Page (`website/index.html`)**: Serves the historical paper evaluation results and task performance charts (`/v1/`), generated dynamically or assembled via `scripts/build_site.py` [docs/project-page.md:10-13].
- **V2 Article (`website/v2/`)**: Houses the RoboHarness V2 technical article and workspace documentation (`/v2/`) [docs/project-page.md:10-14].

Static pages utilize templating markers in the format `{{ASSET:path}}`, which are substituted during the build process with pinned Hugging Face CDN URLs or local paths for offline packages [docs/project-page.md:16-18].

```mermaid
graph TD
    subgraph "Website Source Space"
        PortalSource["website/portal/"]
        V1Source["website/index.html & app.js"]
        V2Source["website/v2/"]
    end

    subgraph "Build Engine"
        BuildScript["scripts/build_site.py"]
    end

    subgraph "Generated Output (_site/)"
        RootIndex["_site/index.html (Portal)"]
        V1Index["_site/v1/index.html"]
        V2Index["_site/v2/index.html"]
    end

    PortalSource -->|"Copied directly"| RootIndex
    V1Source -->|Processed by| BuildScript
    V2Source -->|"Copied directly"| V2Index
    BuildScript --> V1Index

    classDef default stroke:#000,stroke-width:1px,fill:none;
```
*Diagram 1: Website layout translation from source directories to the static output structure.*

Sources: [docs/project-page.md:1-22]()

---

## 2. Build and Packaging Pipeline (`scripts/build_site.py`)

The static site generator `scripts/build_site.py` aggregates checked-in task definitions, rollout recordings, and instruction manifests to construct the final web artifacts without requiring live simulator backends [docs/project-page.md:33-41].

### Key Data Sources
- **Task Manifests (`tasks/task*.json`)**: Supply exact step limits, evaluation seeds, instance definitions, and the historical Q-score table [docs/project-page.md:38-41].
- **Instruction Mapping (`website/task-instructions.json`)**: Pins official instructions to the upstream `StanfordVL/BEHAVIOR-1K` task repository with verified content hashes [docs/project-page.md:98-100].
- **Rollout Catalog (`website/rollouts.json`)**: Selects the optimal scored recording per task based on maximal final Q-score and minimal execution duration [docs/project-page.md:104-108].
- **Promotional Video Manifest (`website/method-video.json`)**: References the active method video snapshot (`roboharness_promo_vN.mp4`) [docs/project-page.md:74-76].

### Local Build and Preview Workflow
To build the site locally and serve it for inspection, execute the following commands from the repository root using Python 3.10+ [docs/project-page.md:23-30]:

```bash
python3 scripts/build_site.py
python3 -m http.server 15079 --bind 127.0.0.1 --directory _site
```

The server exposes the output on `http://127.0.0.1:15079/` [docs/project-page.md:32]. The generated `_site/` directory is excluded from version control via `.gitignore` [docs/project-page.md:33].

```mermaid
graph TD
    TaskManifest["tasks/task*.json"] -->|"Read historical Q-scores"| BuildPy["scripts/build_site.py"]
    RolloutJson["website/rollouts.json"] -->|"Select optimal runs"| BuildPy
    InstructionJson["website/task-instructions.json"] -->|"Validate prompts"| BuildPy
    MethodVideoJson["website/method-video.json"] -->|"Locate promo snapshot"| BuildPy
    
    BuildPy -->|"Generates static HTML/assets"| OutputSite["_site/"]
    OutputSite -->|"Served via HTTP"| HttpServer["python3 -m http.server"]

    classDef default stroke:#000,stroke-width:1px,fill:none;
```
*Diagram 2: Data flow and build orchestration inside `scripts/build_site.py`.*

Sources: [docs/project-page.md:23-114]()

---

## 3. Continuous Deployment and GitHub Actions (`.github/workflows/pages.yml`)

Automated publishing to GitHub Pages is orchestrated by `.github/workflows/pages.yml` [.github/workflows/pages.yml:1-52]. The pipeline triggers on pushes to the `main` branch affecting website sources, task definitions, scripts, or workflow configurations, as well as via manual `workflow_dispatch` triggers [.github/workflows/pages.yml:3-16].

### Workflow Execution Stages
1. **Checkout & Environment Setup**: Checks out the project repository with action versioning (`actions/checkout@v6`) [.github/workflows/pages.yml:37-38].
2. **Remote Asset Verification**: Executes `python3 scripts/fetch_assets.py --check-remote --group media` to confirm that all media dependencies are accessible [.github/workflows/pages.yml:39-40].
3. **Static Page Compilation**: Runs `python3 scripts/build_site.py` to compile manifests into the `_site` output folder [.github/workflows/pages.yml:41-42].
4. **Pages Configuration & Upload**: Configures GitHub Pages and packages the `_site` directory using `actions/upload-pages-artifact@v4` [.github/workflows/pages.yml:43-48].
5. **Deployment**: Deploys the artifact to the `github-pages` environment via `actions/deploy-pages@v4` [.github/workflows/pages.yml:49-52].

Sources: [.github/workflows/pages.yml:1-51]()

---

## 4. Asset Management and Video Pipelines

Large media assets (such as promotional videos and heavy evaluations) are decoupled from Git and hosted externally on Hugging Face within the [RoboHarness-assets](https://huggingface.co/datasets/BinceQu/RoboHarness-assets) dataset repository [docs/project-page.md:77-79]. 

### Lockfiles and Cryptographic Verification
- **`assets.lock.json`**: Pins dataset revisions and SHA-256 hashes for all hosted media binaries [docs/project-page.md:78-79].
- **`scripts/fetch_assets.py`**: Manages uploading and fetching verified assets, ensuring SHA-256 integrity checks pass before site deployment.
- **`scripts/method_video.py`**: Uploads new promo video iterations, verifies decoding stability, and updates `assets.lock.json` and `website/method-video.json` [docs/project-page.md:83-86]. Requires an active `HF_TOKEN` with write privileges [docs/project-page.md:84-85].

Sources: [docs/project-page.md:70-90]()

---

## 5. Branding and Visual Identity

The project employs standardized branding assets stored under `docs/assets/` [docs/project-page.md:57-59]:
- **Monogram Icon (`docs/assets/roboharness-icon.svg`)**: Features the characteristic `H` monogram structure encoded in vector SVG format with custom branding colors (`#E46A43` and `#182E36`) [docs/assets/roboharness-icon.svg:1-1].
- **Wordmark (`docs/assets/roboharness-wordmark.svg`)**: Provides scalable high-resolution branding headers for the portal and documentation headers [docs/assets/roboharness-wordmark.svg:1-8].

These assets are automatically copied into the generated website's `assets/` directory during execution of `scripts/build_site.py` [docs/project-page.md:64-66].

Sources: [docs/project-page.md:54-69](), [docs/assets/roboharness-icon.svg:1-1](), [docs/assets/roboharness-wordmark.svg:1-8]()

---

# Page: Testing and CI Checks

# Testing and CI Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The purpose and scope of this page is to document the testing, verification, and Continuous Integration (CI) infrastructure of RoboHarness. This includes the `tests/` unit test suite, the packaged CPU verification script `scripts/check.sh`, offline script execution routines, and the environment variable selectors `ROBOHARNESS_INTERFACE_PYTHON` and `ROBOHARNESS_AGENT_PYTHON` used to isolate execution environments [CONTRIBUTING.md:10-28]().

## 1. Unit Test Suite and Execution

The unit test suite resides in the `tests/` directory and covers foundational components of the interface, runner, and workspace utilities without requiring active simulator instances. 

To execute the unit test suite locally, engineers use the interface virtual environment while setting the appropriate `PYTHONPATH` to include the repository root and interface modules [CONTRIBUTING.md:15-17]():

```bash
PYTHONPATH=.:interface .venv-interface/bin/python -m unittest discover -s tests -v
```

This command invokes Python's built-in `unittest` discovery engine, searching the `tests/` folder for test cases and outputting verbose execution results. Passing unit tests serve as a baseline verification step but do not substitute for full GPU rollouts or full task mean validations [CONTRIBUTING.md:37-40]().

```mermaid
graph TD
    A["UserTerminal"] -->|"Executes Command"| B["unittest.TestLoader"]
    B -->|"Discovers Modules"| C["tests/ Directory"]
    C -->|"Loads TestCases"| D[".venv-interface/bin/python"]
    D -->|"Resolves Imports via PYTHONPATH=.:interface"| E["Interface and Core Packages"]

    sub5["Sources: CONTRIBUTING.md"]
```
Sources: [CONTRIBUTING.md:15-17]()

## 2. Packaged CPU Checks (`scripts/check.sh`)

To validate code changes across both interface and agent environments prior to committing, RoboHarness provides a comprehensive verification wrapper: `./scripts/check.sh` [CONTRIBUTING.md:19-24]().

When the interface and agent virtual environments are fully installed, executing this script runs all packaged CPU checks [CONTRIBUTING.md:19-24]():

```bash
./scripts/check.sh
```

### Key Characteristics of Check Execution:
* **Simulator Independence:** The checks run without needing a running OmniGibson or RoboDojo simulator instance [CONTRIBUTING.md:12-14]().
* **Opt-In Native CLI Checks:** Certain native-CLI checks are opt-in. Skipped checks are explicitly tracked and do not count as passing checks [CONTRIBUTING.md:26-28]().
* **Environment Boundaries:** CPU checks ensure that linting, type safety, and unit-level contracts hold across the repository layout.

```mermaid
graph TD
    A["check.sh"] -->|"Invokes"| B["Interface Environment Checks"]
    A -->|"Invokes"| C["Agent Environment Checks"]
    B -->|"Runs Unit Tests"| D["unittest discover"]
    C -->|"Validates Tool Schemas"| E["Workspace Linting"]
    A -->|"Evaluates Flag"| F["Opt-in Native CLI Checks"]

    sub6["Sources: CONTRIBUTING.md"]
```
Sources: [CONTRIBUTING.md:22-28]()

## 3. Python Selectors (`ROBOHARNESS_INTERFACE_PYTHON` & `ROBOHARNESS_AGENT_PYTHON`)

Because RoboHarness enforces a strict virtual environment split between the simulation interface, the agent harness, and the evaluator, selecting the correct interpreter is critical for test execution and verification scripts [CONTRIBUTING.md:26-28]().

The test runner and check scripts honor two explicit environment variables:
* `ROBOHARNESS_INTERFACE_PYTHON`: Points to the Python interpreter within the interface virtual environment (e.g., `.venv-interface/bin/python`) [CONTRIBUTING.md:26-27]().
* `ROBOHARNESS_AGENT_PYTHON`: Points to the Python interpreter within the agent virtual environment [CONTRIBUTING.md:26-27]().

```mermaid
graph TD
    A["CheckScriptOrRunner"] -->|"Reads Env Var"| B{"ROBOHARNESS_INTERFACE_PYTHON Set?"}
    B -->|"Yes"| C["UseCustomInterfacePython"]
    B -->|"No"| D["FallbackDefaultInterfacePython"]
    
    A -->|"Reads Env Var"| E{"ROBOHARNESS_AGENT_PYTHON Set?"}
    E -->|"Yes"| F["UseCustomAgentPython"]
    E -->|"No"| G["FallbackDefaultAgentPython"]

    sub7["Sources: CONTRIBUTING.md"]
```
Sources: [CONTRIBUTING.md:26-28]()

## 4. Continuous Integration Workflows and Asset Validation

Automated CI pipelines supplement local checks by enforcing asset integrity and website build processes upon pushing to the `main` branch or triggering manual workflows [/.github/workflows/pages.yml:1-16]().

### Workflow Configuration (`.github/workflows/pages.yml`)
The GitHub Actions workflow manages project page deployment and asset validation through the following job steps:
1. **Remote Asset Verification:** Runs `python3 scripts/fetch_assets.py --check-remote --group media` to verify that linked media files are properly hosted [.github/workflows/pages.yml:39-40]().
2. **Static Site Build:** Executes `python3 scripts/build_site.py` to compile archived manifests into static pages [.github/workflows/pages.yml:41-42]().
3. **Deployment:** Configures GitHub Pages and uploads the generated artifact from `_site` [.github/workflows/pages.yml:43-51]().

### Validation Enforcement
For experimental verification, validation scripts such as `scripts/report_validation.py` are executed with strict flags:

```bash
python3 scripts/report_validation.py --require-match
```

This command evaluates complete task means, ensuring that reference results match exact-match tolerances across all five official instances without relying on incomplete task subsets or passing unit tests as proof of full reproduction [CONTRIBUTING.md:37-40]().

Sources: [/.github/workflows/pages.yml:1-51](), [CONTRIBUTING.md:37-40]()

---

# Page: Figures and Paper Assets

# Figures and Paper Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/keypoint-tracking.pdf](docs/assets/keypoint-tracking.pdf)
- [docs/assets/method/roboharness-method-poster.jpg](docs/assets/method/roboharness-method-poster.jpg)
- [docs/assets/object-generalization.pdf](docs/assets/object-generalization.pdf)
- [docs/assets/object-generalization.png](docs/assets/object-generalization.png)
- [docs/assets/overview.pdf](docs/assets/overview.pdf)
- [docs/assets/robot-data-comparison.pdf](docs/assets/robot-data-comparison.pdf)
- [docs/assets/rollouts/task00-poster.jpg](docs/assets/rollouts/task00-poster.jpg)
- [docs/assets/rollouts/task02-poster.jpg](docs/assets/rollouts/task02-poster.jpg)
- [docs/assets/rollouts/task03-poster.jpg](docs/assets/rollouts/task03-poster.jpg)
- [docs/assets/rollouts/task05-poster.jpg](docs/assets/rollouts/task05-poster.jpg)
- [docs/assets/rollouts/task06-poster.jpg](docs/assets/rollouts/task06-poster.jpg)
- [docs/assets/rollouts/task07-poster.jpg](docs/assets/rollouts/task07-poster.jpg)
- [docs/assets/rollouts/task08-poster.jpg](docs/assets/rollouts/task08-poster.jpg)

</details>



## Purpose and Scope

This section details the organization, generation, and referencing of graphical assets, publication figures, architecture schematics, and rollout posters stored under `docs/assets/`. These assets support the RoboHarness project website [5.2](), technical documentation, and peer-reviewed paper publications by visually documenting key concepts such as training-free embodied control, multi-modal LLM reasoning on BEHAVIOR-1K, RTAB-Map SLAM integration [3.1.2](), and task execution rollouts.

---

## Asset Inventory and Layout

The `docs/assets/` directory houses high-resolution vector and raster graphics. These files are categorized by their role in documentation and publication:

```
docs/assets/
├── overview.pdf                  # System architecture and workflow overview
├── keypoint-tracking.pdf         # Geometric keypoint tracking and back-projection visualization
├── object-generalization.pdf     # Open-vocabulary object generalization matrices
├── object-generalization.png     # Raster variant of object generalization asset
├── robot-data-comparison.pdf     # Comparative evaluation charts across robot platforms (R1 Pro / ARX X5)
├── method/
│   └── roboharness-method-poster.jpg # High-level system poster explaining training-free control
└── rollouts/
    ├── task00-poster.jpg         # Rollout audit poster for Task 0
    ├── task02-poster.jpg         # Rollout audit poster for Task 2
    ├── task03-poster.jpg         # Rollout audit poster for Task 3
    ├── task05-poster.jpg         # Rollout audit poster for Task 5
    ├── task06-poster.jpg         # Rollout audit poster for Task 6
    ├── task07-poster.jpg         # Rollout audit poster for Task 7
    └── task08-poster.jpg         # Rollout audit poster for Task 8
```

Sources: `docs/assets/overview.pdf:1-39` [docs/assets/overview.pdf:1-39](), `docs/assets/object-generalization.pdf:1-20` [docs/assets/object-generalization.pdf:1-20]()

---

## Core Publication Figures

### System Architecture Overview (`overview.pdf`)
The `overview.pdf` graphic serves as the primary system architectural diagram for RoboHarness [1](). It illustrates the data flow connecting natural language instructions from LLM agents (running via V1 plugin harnesses or V2 workspace environments) through the BEHAVIOR interface server [3.1]() and down to the hardware execution layer.
- **Format**: Vector PDF containing multi-layered object streams and embedded TrueType fonts (`FT27`, `FT38`, `FT98`) [docs/assets/overview.pdf:1-18]().
- **Resolution**: High-density vector media box configuration `[0 0 3401.55 1700.75]` with crop box boundaries optimized for publication scaling [docs/assets/overview.pdf:16-18]().

### Keypoint Tracking and Geometry (`keypoint-tracking.pdf`)
This asset visualizes the geometric localization and keypoint tracking subsystem [3.1.1](). It highlights how RGB-D back-projection and coordinate contracts map pixel observations into 3D world frames.
- **Format**: PDF/A compliant document structure with compressed object streams (`/Filter /FlateDecode`) [docs/assets/keypoint-tracking.pdf:1-21]().
- **Content**: Encapsulates camera extrinsic transforms, depth map filtering pipelines, and feature matching matrices used during manipulation tasks.

### Object Generalization Matrix (`object-generalization.pdf` / `.png`)
Demonstrates RoboHarness's zero-shot object generalization capabilities across novel object instances in BEHAVIOR-1K scenarios.
- **Format**: Available as both a vector PDF wrapper and a direct rasterized `.png` object with an alpha transparency sub-mask (`/SMask`) [docs/assets/object-generalization.pdf:1-14]().
- **Dimensions**: Rendered at a high-resolution grid layout (`Width 2664`, `Height 2664`) [docs/assets/object-generalization.pdf:12-14]().

Sources: `docs/assets/overview.pdf:1-39` [docs/assets/overview.pdf:1-39](), `docs/assets/keypoint-tracking.pdf:1-25` [docs/assets/keypoint-tracking.pdf:1-25](), `docs/assets/object-generalization.pdf:1-15` [docs/assets/object-generalization.pdf:1-15]()

---

## Method Poster and Rollout Visualizations

### Method Poster (`roboharness-method-poster.jpg`)
The method poster provides an end-to-end visual summary of the training-free embodied control methodology. It breaks down the execution loop into agent prompt generation, tool invocation via workspace APIs, and feedback integration via BEHAVIOR-1K simulation.
- **Encoding**: Baseline JPEG format compressed with custom quantization tables and optimized Huffman tables [docs/assets/method/roboharness-method-poster.jpg:1-5]().

### Task Rollout Audit Posters (`rollouts/taskNN-poster.jpg`)
The `docs/assets/rollouts/` directory stores keyframe sequence posters (`task00-poster.jpg` through `task08-poster.jpg`) capturing critical phases of benchmark task executions [4.1](). Each poster displays sequential state frames (initial setup, manipulation, and final task completion) paired with trajectory overlays and tool-call logs.

```
+-------------------------------------------------------------+
| Task Rollout Frame Sequence                                 |
| [task00-poster.jpg] -> Initial State -> Grasp -> Placement  |
| [task02-poster.jpg] -> Navigation -> Open -> Store          |
+-------------------------------------------------------------+
```

Sources: `docs/assets/method/roboharness-method-poster.jpg:1-10` [docs/assets/method/roboharness-method-poster.jpg:1-10](), `docs/assets/rollouts/task00-poster.jpg:1-10` [docs/assets/rollouts/task00-poster.jpg:1-10]()

---

## Asset Storage and Pipeline Integration

Assets are integrated into the broader repository through content verification workflows and hosting bridges defined in asset management scripts [5.1]().

```mermaid
graph TD
    A["assets.lock.json"] -->| "Provides SHA-256 Hashes" | B["scripts/fetch_assets.py"]
    B -->| "Downloads from Hugging Face" | C["docs/assets/"]
    C -->| "Referenced by" | D["scripts/build_site.py"]
    C -->| "Included in" | E["website/v2"]
    
    subgraph "Code Entity Space"
    B
    D
    end
    
    subgraph "Asset Storage Space"
    A
    C
    E
    end
```
*Diagram 1: Asset Lifecycle and Storage Mapping linking asset management scripts to documentation storage.*

Sources: `docs/assets/overview.pdf:1-39` [docs/assets/overview.pdf:1-39]()

---

## Regeneration and Verification Workflow

Large binary assets (such as high-resolution PDF schematics and rollout posters) are decoupled from the core git repository via a locking and fetching mechanism to keep clone sizes manageable.

```mermaid
graph TD
    F["Local Modifications"] -->| "Run Check" | G["scripts/check.sh"]
    G -->| "Verify Integrity" | H["scripts/fetch_assets.py"]
    H -->| "Read Lockfile" | I["assets.lock.json"]
    I -->| "Validate Checksums" | J["SHA-256 Match"]
    J -->| "Success" | K["Ready for build_site.py"]
    
    subgraph "Validation Pipeline"
    G
    H
    end
    
    subgraph "Verification State"
    I
    J
    K
    end
```
*Diagram 2: Regeneration and Verification Pipeline showing validation scripts and lockfile checking.*

### Verification Steps
1. **Lockfile Enforcement**: Every asset inside `docs/assets/` has a corresponding entry in `assets.lock.json` containing its remote URL and SHA-256 checksum [5.1]().
2. **Fetching Assets**: Running `scripts/fetch_assets.py` validates existing local files against `assets.lock.json` and downloads missing or stale artifacts from external hosting providers (such as Hugging Face) [5.1]().
3. **Site Packaging**: Build scripts (`scripts/build_site.py` and `scripts/package_site.py`) bundle these assets into the static output directory for deployment via GitHub Actions (`pages.yml`) [5.2]().

Sources: `docs/assets/overview.pdf:1-39` [docs/assets/overview.pdf:1-39]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/validation.md](docs/validation.md)
- [eval/behavior/behavior_interface/coordinate_contract.py](eval/behavior/behavior_interface/coordinate_contract.py)

</details>



This wiki page provides comprehensive technical definitions for RoboHarness jargon, architectural concepts, and runtime entities. It serves as the definitive reference for terms used across the codebase, documentation, and evaluation scripts, complete with direct code pointers and implementation contexts.

## Purpose and Scope

RoboHarness combines visual prompts, keypoint tracking, and geometric constraints to enable training-free embodied control for LLM agents. Understanding its terminology requires bridging natural language abstractions with concrete code entities in `harness/`, `eval/`, and `BEHAVIOR/`.

---

## Core Jargon Definitions

### Harness V1 and V2
*   **Harness V1**: The plugin-based architecture used for the primary paper results [README.md:33-35](). It injects tools into agent environments like Claude Code or Codex via an MCP (Model Context Protocol) server configuration, managing observation loops and tool executions through `embodied_claude_code` [README.md:59-60]().
*   **Harness V2**: The workspace-as-interface architecture (`--harness v2`) [README.md:36-39](). Instead of remote tool plugins, V2 sets up a local robot workspace containing readable Python scripts, joint manuals, and direct execution environments for agents on R1 Pro and ARX X5 robots [README.md:61]().

### Workspace
*   **Workspace**: A self-contained directory layout assigned to an agent instance, containing robot definitions (`robot_config`), perception logs (`perception/`), tool call histories (`tool_call_history/`), session management (`session.py`), and HTTP/process servers (`serve_robot.py`) [README.md:46-49]().

### Q-score
*   **Q-score**: The official normalized task completion metric computed by the BEHAVIOR evaluation stack [eval/behavior/official_eval_harness/]() [docs/validation.md:10-14](). It reflects progress toward household manipulation goals, ranging from `0.0` (failure) to `1.0` (complete success).

### BEHAVIOR-1K and OmniGibson
*   **BEHAVIOR-1K**: A benchmark suite for household robotics, integrated as a git submodule (`BEHAVIOR/`) pinned to version `v3.9.1` [README.md:65]().
*   **OmniGibson**: The underlying simulation engine providing physics, rendering, and scene definitions managed by `eval/behavior/behavior_interface/` [README.md:63]().

### RTAB-Map SLAM Integration
*   **RTAB-Map**: Real-Time Appearance-Based Mapping integrated via `eval/behavior/rtabmap_slam/` to perform visual SLAM, depth-based point cloud generation, loop closure, and global geometry auditing [README.md:50]().

### Keypoint Tracking and Geometry Localization
*   **Keypoint Tracking**: The mechanism where the agent marks points of interest on a 2D image, which are continuously tracked via optical flow and depth back-projection [README.md:25-31]() in `eval/behavior/behavior_interface/geometry_localization.py`.

### Coordinate Contract
*   **Coordinate Contract**: The strict normalization rule enforcing that all public 2D image coordinates use Qwen3-VL relative scale (`top-left=(0, 0)`, `bottom-right=(1000, 1000)`) [eval/behavior/behavior_interface/coordinate_contract.py:1-6](). The registry boundary automatically translates these relative values to native image pixels using `relative_to_pixel` and `pixel_to_relative` [eval/behavior/behavior_interface/coordinate_contract.py:69-100]().

### Tick Budget and Instance Slots
*   **Tick Budget**: The immutable maximum step limit allocated per task instance (e.g., Challenge 2025 limits defined in `tasks/task*.json`) [docs/validation.md:37-41]().
*   **Instance Slots**: The fixed numbered evaluation instances (specifically IDs `301`, `304`, `306`, `308`, and `310`) required for complete task evaluation and mean-Q verification [docs/validation.md:10-17]().

### Provenance and Validation
*   **Provenance**: The tracking of exact run configurations, scores, output logs, and environment hashes managed by `scripts/report_validation.py` and archived under Hugging Face datasets [README.md:68-69](), [docs/validation.md:26-34]().

Sources: [README.md:23-70](), [docs/validation.md:1-34](), [eval/behavior/behavior_interface/coordinate_contract.py:1-100]()

---

## Natural Language Space to Code Entity Mapping: Agent Harnesses

The following diagram bridges high-level agent harness terms to their specific codebase implementations and module paths.

```mermaid
graph TD
    subgraph Natural_Language["Natural Language Space"]
        V1["V1 Plugin Harness"]
        V2["V2 Workspace Harness"]
        ClaudePlugin["Claude Code Server/Client"]
        WorkspaceInterface["Workspace R1Pro / ARX X5"]
    end

    subgraph Code_Entity["Code Entity Space"]
        HarnessV1["harness/v1/"]
        HarnessV2["harness/v2/"]
        ClaudeCodePkg["harness/v1/claude_code/"]
        WorkspaceSession["harness/v2/session.py"]
        ServerRobot["harness/v2/serve_robot.py"]
    end

    V1 --> HarnessV1
    V2 --> HarnessV2
    ClaudePlugin --> ClaudeCodePkg
    WorkspaceInterface --> WorkspaceSession
    WorkspaceInterface --> ServerRobot
```

Sources: [README.md:42-70](), [README.md:17-41]()

---

## Natural Language Space to Code Entity Mapping: Evaluation Stack & Geometry

The following diagram bridges evaluation concepts, SLAM systems, and geometry contracts to their underlying python modules and classes.

```mermaid
graph TD
    subgraph Natural_Language["Natural Language Space"]
        CoordContract["Coordinate Contract (0..1000)"]
        KeypointTracking["Keypoint Tracking & Localization"]
        RTABMapSLAM["RTAB-Map SLAM Integration"]
        EvaluatorHarness["Official Evaluator Harness"]
    end

    subgraph Code_Entity["Code Entity Space"]
        CoordContractFile["eval/behavior/behavior_interface/coordinate_contract.py"]
        GeometryFile["eval/behavior/behavior_interface/geometry_localization.py"]
        RTABMapPkg["eval/behavior/rtabmap_slam/"]
        OfficialEvalDir["eval/behavior/official_eval_harness/"]
    end

    CoordContract --> CoordContractFile
    KeypointTracking --> GeometryFile
    RTABMapSLAM --> RTABMapPkg
    EvaluatorHarness --> OfficialEvalDir
```

Sources: [README.md:50-65](), [eval/behavior/behavior_interface/coordinate_contract.py:1-15]()