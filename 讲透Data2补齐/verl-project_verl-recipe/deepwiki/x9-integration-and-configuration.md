<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page Integration and Configuration · fetched 2026-11-22 -->

# Integration and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [specRL/histoSpec/README.md](specRL/histoSpec/README.md)
- [specRL/histoSpec/cache_manager.py](specRL/histoSpec/cache_manager.py)
- [specRL/histoSpec/config/specRL_trainer.yaml](specRL/histoSpec/config/specRL_trainer.yaml)
- [specRL/histoSpec/fsdp_workers.py](specRL/histoSpec/fsdp_workers.py)
- [specRL/histoSpec/main_ppo.py](specRL/histoSpec/main_ppo.py)
- [specRL/histoSpec/vllm_plugin/__init__.py](specRL/histoSpec/vllm_plugin/__init__.py)
- [specRL/histoSpec/vllm_plugin/patch.py](specRL/histoSpec/vllm_plugin/patch.py)
- [specRL/histoSpec/vllm_plugin/patch_utils.py](specRL/histoSpec/vllm_plugin/patch_utils.py)
- [specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py](specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py)
- [specRL/histoSpec/vllm_plugin/v0_10_0/patch.py](specRL/histoSpec/vllm_plugin/v0_10_0/patch.py)

</details>



## Purpose and Scope

This document explains how to integrate the HistoSpec speculative decoding system into existing verl-recipe training workflows. It covers the installation of required dependencies, replacement of the main training entry point with `recipe.specRL.histoSpec.main_ppo`, and the configuration of the distributed cache infrastructure.

HistoSpec provides a model-free speculative decoding approach that achieves up to **2.1x speedup** in RL rollouts by leveraging historical response segments stored in a suffix-tree-based cache.

---

## Installation Requirements

HistoSpec requires additional C++ dependencies to support the **Suffix-Tree-based Distributed Draft Server**, which manages historical response caching and indexing.

### System Dependencies

The following packages must be installed to support gRPC communication and the high-performance suffix tree implementation:

| Package | Purpose |
|---------|---------|
| `libprotobuf-dev`, `protobuf-compiler` | Protocol buffer serialization |
| `libgrpc-dev`, `libgrpc++-dev` | gRPC communication framework |
| `libxxhash-dev` | Fast hashing for suffix tree nodes |
| `libboost-all-dev` | Boost C++ libraries for data structures |
| `cmake` | Build system for C++ extensions |

```bash
sudo apt install -y libprotobuf-dev protobuf-compiler libprotoc-dev \
    libgrpc-dev libgrpc++-dev protobuf-compiler-grpc \
    libxxhash-dev libboost-all-dev cmake
```

### Python Package Installation

After system dependencies are installed, the `specRL` package and a specific version of `verl` must be installed:

```bash
pip install verl@git+https://github.com/verl-project/verl.git@ccd7d934f91be98bb3732c78bd1870fa39c399ad
pip install git+https://github.com/He-Jingkai/specRL.git --no-build-isolation -v
```

**Sources**: [specRL/histoSpec/README.md:32-44]()

---

## Entry Point Replacement

To enable HistoSpec, the standard `verl.trainer.main_ppo` entry point is replaced with `recipe.specRL.histoSpec.main_ppo`. This module initializes the `SpecRLTaskRunner` and `SpecRLRayPPOTrainer` which orchestrate the cache infrastructure.

### Code Entity Mapping

```mermaid
graph TD
    subgraph "Standard verl"
        BaseMain["verl.trainer.main_ppo"]
        BaseRunner["PPOTaskRunner"]
    end

    subgraph "HistoSpec Recipe"
        HistoMain["recipe.specRL.histoSpec.main_ppo"]
        HistoRunner["SpecRLTaskRunner"]
        HistoTrainer["SpecRLRayPPOTrainer"]
        CacheMgr["CacheManager"]
        CacheWrk["CacheWorker"]
    end

    HistoMain -- "calls" --> HistoRunner
    HistoRunner -- "initializes" --> HistoTrainer
    HistoTrainer -- "manages" --> CacheMgr
    CacheMgr -- "spawns (Ray remote)" --> CacheWrk
    CacheWrk -- "runs" --> Srv["RolloutCacheServer (gRPC)"]
```

**Diagram: Integration Component Mapping**

### Script Modifications

Update your training scripts to point to the recipe's main module:

**Before**:
```bash
python3 -m verl.trainer.main_ppo --config-name=ppo_trainer ...
```

**After**:
```bash
python3 -m recipe.specRL.histoSpec.main_ppo --config-name=specRL_trainer ...
```

The `specRL_trainer.yaml` configuration inherits from `ppo_trainer` but adds necessary hooks for speculative decoding.

**Sources**: [specRL/histoSpec/main_ppo.py:35-42](), [specRL/histoSpec/config/specRL_trainer.yaml:5-7]()

---

## Configuration and Cache Management

The `CacheManager` class handles the lifecycle of the distributed suffix cache. It determines whether to enable caching based on the `actor_rollout_ref.rollout.enable_spec_decoding` configuration.

### Core Components

1.  **CacheWorker**: A Ray remote actor (`@ray.remote(num_cpus=1)`) that runs a gRPC-based `RolloutCacheServer` on each compute node [specRL/histoSpec/cache_manager.py:29-36]().
2.  **CPU Affinity**: To prevent interference with GPU training, the cache server process is pinned to specific CPU cores (default cores 0-20) [specRL/histoSpec/cache_manager.py:58-63]().
3.  **vLLM Patching**: The `SpecRLActorRolloutRefWorker` applies runtime patches to vLLM (specifically targeting v1 engine and version 0.10.0) to support speculative decoding via the `specRL_plugin` [specRL/histoSpec/fsdp_workers.py:25-36](), [specRL/histoSpec/vllm_plugin/patch.py:25-58]().

### Configuration Overrides

Speculative decoding is enabled by default. It can be disabled via Hydra overrides:

```bash
python3 -m recipe.specRL.histoSpec.main_ppo \
    +actor_rollout_ref.rollout.enable_spec_decoding=False
```

**Sources**: [specRL/histoSpec/README.md:46-49](), [specRL/histoSpec/cache_manager.py:161-177]()

---

## Data Flow and Speculative Execution

HistoSpec modifies the vLLM execution path to include a rejection sampling step based on draft tokens retrieved from the suffix cache.

### Execution Flow

```mermaid
sequenceDiagram
    participant Worker as SpecRLActorRolloutRefWorker
    participant vLLM as vLLM Engine (Patched)
    participant Cache as RolloutCacheServer (gRPC)
    
    Worker->>vLLM: generate(prompt_ids)
    vLLM->>Cache: GetDraft(prefix)
    Cache-->>vLLM: draft_token_ids
    vLLM->>vLLM: Target Model Forward (Draft + 1)
    vLLM->>vLLM: rejection_sample_bugfix()
    vLLM-->>Worker: accepted_tokens
    Worker->>Cache: UpdateCache(prompt, response)
```

**Diagram: HistoSpec Rollout Data Flow**

### vLLM Patching Mechanism
The integration uses a `specRLPatch` utility to perform in-place modification of vLLM classes like `WorkerBase` [specRL/histoSpec/vllm_plugin/patch_utils.py:25-76](). This allows HistoSpec to inject logic into the `GPUModelRunner` and `RejectionSampler` without modifying the upstream vLLM source code directly.

Key bugfixes are applied to the rejection sampling kernels (e.g., `sample_recovered_tokens_kernel_bugfix`) to ensure stability during RL training [specRL/histoSpec/vllm_plugin/v0_10_0/patch.py:63-110]().

**Sources**: [specRL/histoSpec/vllm_plugin/patch.py:25-58](), [specRL/histoSpec/vllm_plugin/v0_10_0/patch.py:156-171](), [specRL/histoSpec/cache_manager.py:180-195]()

---

## Troubleshooting

| Issue | Potential Cause | File Reference |
|-------|-----------------|----------------|
| `specRL requires vllm==0.10.0` | Incompatible vLLM version | [specRL/histoSpec/vllm_plugin/patch.py:54]() |
| Cache server port conflict | Port 6378 already in use | [specRL/histoSpec/cache_manager.py:38]() |
| Plugin ignored | `VLLM_USE_V1` not set to 1 | [specRL/histoSpec/vllm_plugin/patch.py:40-47]() |
| Build failure | Missing `libxxhash-dev` or `libgrpc-dev` | [specRL/histoSpec/README.md:37-40]() |

**Sources**: [specRL/histoSpec/README.md:47-56](), [specRL/histoSpec/vllm_plugin/patch.py:40-55]()

---

