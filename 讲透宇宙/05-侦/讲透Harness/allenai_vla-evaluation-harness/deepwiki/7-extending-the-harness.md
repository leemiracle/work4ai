<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/vla-evaluation-harness · page 7 Extending the Harness · fetched 2026-11-13 -->

# Extending the Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/architecture.md](docs/architecture.md)
- [skills/add-benchmark/SKILL.md](skills/add-benchmark/SKILL.md)
- [skills/add-model-server/SKILL.md](skills/add-model-server/SKILL.md)
- [src/vla_eval/connection.py](src/vla_eval/connection.py)
- [src/vla_eval/model_servers/base.py](src/vla_eval/model_servers/base.py)
- [src/vla_eval/runners/live_runner.py](src/vla_eval/runners/live_runner.py)
- [src/vla_eval/runners/sync_runner.py](src/vla_eval/runners/sync_runner.py)
- [src/vla_eval/runners/vector_runner.py](src/vla_eval/runners/vector_runner.py)
- [tests/test_connection.py](tests/test_connection.py)

</details>



This wiki page serves as a high-level guide for contributors looking to extend the `vla-evaluation-harness` by adding new simulation benchmarks or VLA model servers. It outlines the extension philosophy, links to detailed child pages for step-by-step implementation, and highlights the automated agent skills and RFC design processes.

For detailed instructions, refer to the child pages:
- [Adding a New Benchmark](#7.1)
- [Adding a New Model Server](#7.2)
- [Agent Skills and RFC Process](#7.3)

---

## Extension Philosophy

The harness employs a decoupled architecture where benchmarks and model servers communicate via a language-agnostic WebSocket and msgpack binary protocol [docs/architecture.md:28-47](). This design ensures clean separation of concerns:
- **Benchmarks** execute inside isolated Docker containers with optional GPU support for rendering, eliminating simulator dependency conflicts [docs/architecture.md:37-47]().
- **Model Servers** run on the host or dedicated environments, managed via PEP 723 `uv` scripts with inline dependency metadata [CONTRIBUTING.md:24-28]().

Major architectural expansions follow a strict RFC-driven design workflow stored under `docs/rfcs/` [CONTRIBUTING.md:110]().

Sources: [CONTRIBUTING.md:21-28](), [docs/architecture.md:28-47]()

---

## Adding a New Benchmark

Integrating a new simulation environment requires implementing the `Benchmark` or `StepBenchmark` abstract base classes, containerizing the simulator with a dedicated Dockerfile, and registering it via configuration YAMLs [CONTRIBUTING.md:86-96]().

For a comprehensive step-by-step walkthrough, see [Adding a New Benchmark](#7.1).

Sources: [CONTRIBUTING.md:86-96](), [skills/add-benchmark/SKILL.md:1-40]()

---

## Adding a New Model Server

Model servers wrap external VLA inference policies, exposing standard prediction endpoints over WebSockets. Contributors subclass `PredictModelServer` and package the implementation as an isolated `uv` script [CONTRIBUTING.md:13-14](), [skills/add-model-server/SKILL.md:16-23]().

For a comprehensive step-by-step walkthrough, see [Adding a New Model Server](#7.2).

Sources: [CONTRIBUTING.md:13-14](), [skills/add-model-server/SKILL.md:16-23]()

---

## Agent Skills and RFC Process

The repository contains automated scaffolding and agent skills under `skills/` (such as `add-benchmark`, `add-model-server`, and `run-evaluation`) to assist contributors and AI coding assistants [AGENTS.md:75-79](). Architectural changes are governed by the RFC proposal process in `docs/rfcs/` [CONTRIBUTING.md:110]().

For details on agent wiring and design-proposal workflows, see [Agent Skills and RFC Process](#7.3).

Sources: [AGENTS.md:75-79](), [CONTRIBUTING.md:110]()

---

## Technical Mapping: From Concept to Code

The following diagrams bridge natural language extension goals to concrete codebase entities.

### Benchmark Extension Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Add ManiSkill Benchmark'"]
        B["'Define Observations'"]
        C["'Compute Success'"]
    end

    subgraph "Code Entity Space"
        A --> D["StepBenchmark"]
        B --> E["make_obs()"]
        C --> G["get_result()"]
        D --> H["src/vla_eval/benchmarks/maniskill2/benchmark.py"]
    end

    subgraph "Configuration & Registry"
        H --> I["configs/benchmarks/maniskill2/eval.yaml"]
        I --> J["vla_eval.registry"]
    end
```
Sources: [CONTRIBUTING.md:86-96](), [src/vla_eval/benchmarks/base.py:1-50]()

### Model Server Extension Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        K["'Integrate OpenVLA Server'"]
        L["'Enable Action Chunking'"]
        M["'Manage Dependencies'"]
    end

    subgraph "Code Entity Space"
        K --> N["PredictModelServer"]
        N --> O["src/vla_eval/model_servers/openvla.py"]
        L --> P["ActionChunkBuffer"]
        M --> Q["PEP 723 Metadata Block"]
        O --> R["serve()"]
    end

    subgraph "CLI Execution"
        R --> S["vla-eval serve --config configs/model_servers/openvla.yaml"]
    end
```
Sources: [CONTRIBUTING.md:13-14](), [src/vla_eval/model_servers/predict.py:1-30](), [skills/add-model-server/SKILL.md:16-43]()

---

## Verification and Testing

Extensions are verified using the built-in smoke-testing and validation CLI (`vla-eval test`) [CONTRIBUTING.md:37-50]():

| Command | Purpose | Requirements |
| :--- | :--- | :--- |
| `vla-eval test --validate` | Validates configuration import strings. | None |
| `vla-eval test --benchmark` | Smoke-tests all benchmark adapters via `EchoModelServer`. | Docker + Benchmark Image |
| `vla-eval test --server` | Smoke-tests all model servers via `StubBenchmark`. | `uv` + GPU + Weights |
| `vla-eval test -c <config>` | Tests a specific model server or benchmark configuration. | Varies |

Sources: [CONTRIBUTING.md:37-50](), [src/vla_eval/cli/main.py:1-60]()

---

