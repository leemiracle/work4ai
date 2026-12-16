<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · page 4 Policy Bundles & Model Integration · fetched 2026-12-07 -->

# Policy Bundles & Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/plugins/pyproject.toml](packages/plugins/pyproject.toml)
- [packages/plugins/src/alpagym_plugins/__init__.py](packages/plugins/src/alpagym_plugins/__init__.py)
- [packages/plugins/src/alpagym_plugins/info.py](packages/plugins/src/alpagym_plugins/info.py)
- [packages/plugins/src/alpagym_plugins/plugins.py](packages/plugins/src/alpagym_plugins/plugins.py)

</details>



The AlpaGym system uses a plugin-based architecture to decouple the core RL harness from specific model implementations and model families. This allows the framework to support diverse architectures (e.g., Qwen-based vision-language models, specialized transformer policies) without modifying the runtime or host control planes. Integration is managed through **Policy Bundles**, which package model weights, inference logic, data processing, and experiment configurations into a single distributable unit.

### Plugin Architecture Overview

The foundation of the integration system is the `PluginRegistry` [packages/plugins/src/alpagym_plugins/plugins.py:19-20](). This registry leverages Python entry points to discover and load external packages that implement the `PolicyBundle` protocol. By using the `alpagym.policy_bundles` entry-point group [packages/plugins/src/alpagym_plugins/plugins.py:58-58](), developers can register new model families that become immediately available to the `alpagym_host` and `alpagym_runtime`.

The following diagram illustrates how the `PluginRegistry` bridges the gap between the installed Python environment and the AlpaGym runtime entities.

**Plugin Discovery and Registry Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model Family"]
        B["Plugin Discovery"]
    end

    subgraph "Code Entity Space"
        C["alpagym.policy_bundles (Entry Point Group)"]
        D["PluginRegistry (Class)"]
        E["metadata.EntryPoint (Object)"]
        F["alpagym_plugins.info (CLI)"]
    end

    A --> C
    B --> D
    D -->|loads| E
    F -->|queries| D
    C -.->|defines| E
```
Sources: [packages/plugins/src/alpagym_plugins/plugins.py:19-60](), [packages/plugins/src/alpagym_plugins/info.py:10-20]()

### Policy Bundle Plugin System

The plugin system ensures that the host plane can validate model checkpoints and configurations before dispatching a run, while the runtime plane can dynamically load the correct inference engine. The `alpagym-info` CLI tool [packages/plugins/src/alpagym_plugins/info.py:10-20]() provides a diagnostic utility to verify which bundles are correctly registered in the current environment.

Key components include:
*   **`PluginRegistry`**: Manages the lifecycle of plugin discovery, including duplicate detection and lazy loading of entry points [packages/plugins/src/alpagym_plugins/plugins.py:22-52]().
*   **`alpagym.policy_bundles`**: The primary entry-point group used to register a `PolicyBundle` [packages/plugins/src/alpagym_plugins/plugins.py:58-58]().
*   **`alpagym.configs`**: An auxiliary group for registering Hydra configuration plugins [packages/plugins/src/alpagym_plugins/plugins.py:59-59]().

For details on implementing the `PolicyBundle` protocol and registering new plugins, see [Plugin Registry & Bundle System](#4.1).

Sources: [packages/plugins/src/alpagym_plugins/plugins.py:1-72](), [packages/plugins/src/alpagym_plugins/info.py:1-25]()

### Alpamayo R1 Bundle

The **Alpamayo R1 Bundle** is the reference implementation of the policy bundle system. it integrates the Alpamayo model family (based on Qwen/Cosmos architectures) into AlpaGym. This bundle includes specialized inference models, data packers for the Cosmos-RL trainer, and bridge functions to patch external libraries.

The integration flow for Alpamayo R1 involves several layers of the stack, as shown below:

**Alpamayo R1 Integration Flow**
```mermaid
graph LR
    subgraph "Model Integration"
        M["AlpamayoR1InferenceModel"]
        B["bundle.py"]
        P["AlpaQwenPacker"]
    end

    subgraph "Runtime Layers"
        IE["InferenceEngine"]
        CA["Cosmos-RL Adapter"]
    end

    B -->|installs| IE
    M -->|executes in| IE
    P -->|provides data to| CA
```
Sources: [alpagym_runtime/inference/alpamayo_r1/bundle.py](), [alpagym_runtime/inference/alpamayo_r1/model.py]() (Note: File paths based on project structure described in child page scope).

Key features of the Alpamayo R1 bundle:
*   **Runtime Bridge**: Functions like `install_alpamayo_r1_runtime_bridge` that configure the inference environment [4.2]().
*   **Data Pipeline**: The `AlpaQwenPacker` and custom `collate_fn` handle the transformation of simulator observations into model-ready tokens [4.2]().
*   **Checkpoint Management**: Scripts for converting between release formats, AlpaGym internal formats, and inference-optimized formats [4.2]().

For details on the Alpamayo R1 implementation, including checkpoint conversion and data packing, see [Alpamayo R1 Bundle](#4.2).

Sources: [packages/plugins/src/alpagym_plugins/plugins.py:55-60](), [packages/plugins/pyproject.toml:12-13]()

---

