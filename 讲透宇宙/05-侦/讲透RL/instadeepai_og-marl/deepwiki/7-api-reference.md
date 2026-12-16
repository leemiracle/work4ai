<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/og-marl · page 7 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/dataset_analysis_demo.ipynb](examples/dataset_analysis_demo.ipynb)
- [examples/dataset_api_demo.ipynb](examples/dataset_api_demo.ipynb)
- [og_marl/vault_utils/analyse_vault.py](og_marl/vault_utils/analyse_vault.py)
- [og_marl/vault_utils/combine_vaults.py](og_marl/vault_utils/combine_vaults.py)
- [og_marl/vault_utils/download_vault.py](og_marl/vault_utils/download_vault.py)
- [og_marl/vault_utils/subsample_bespoke.py](og_marl/vault_utils/subsample_bespoke.py)
- [og_marl/vault_utils/subsample_similar.py](og_marl/vault_utils/subsample_similar.py)
- [og_marl/vault_utils/subsample_smaller.py](og_marl/vault_utils/subsample_smaller.py)
- [pyproject.toml](pyproject.toml)

</details>



This section provides comprehensive API documentation for OG-MARL's core modules and functions. The API reference covers three primary areas: **Vault Utilities** for dataset management, the **Dataset API** for reading and sampling experience data, and the **Environment API** for unified multi-agent environment access.

For detailed information about specific algorithms and training systems, see [Training Systems](#4). For configuration examples, see [Configuration with Hydra](#4.4).

---

## API Categories Overview

OG-MARL's API is organized into three main functional categories, each serving a distinct role in the offline MARL workflow:

| Category | Module(s) | Primary Purpose | Child Page |
|----------|-----------|-----------------|------------|
| **Vault Utilities** | `og_marl.vault_utils` | Download, analyze, and manipulate offline datasets | [Vault Utilities API](#7.1) |
| **Dataset API** | `flashbax.vault` | Read and sample experience data for training | [Dataset API](#7.2) |
| **Environment API** | `og_marl.environments` | Create and interact with multi-agent environments | [Environment API](#7.3) |

---

## High-Level API Architecture

The following diagram illustrates how the three API categories relate to each other in a typical offline MARL workflow:

```mermaid
graph TB
    subgraph "1. Data Acquisition"
        HF[("HuggingFace<br/>Dataset Repository")]
        download["download_and_unzip_vault()"]
        print_opts["print_download_options()"]
    end
    
    subgraph "2. Data Management (Vault Utilities)"
        LocalVault[("Local Vault<br/>source/env/scenario.vlt/uid")]
        
        subgraph "Analysis Functions"
            describe_structure["describe_structure()"]
            describe_returns["describe_episode_returns()"]
            describe_coverage["describe_coverage()"]
            descriptive_summary["descriptive_summary()"]
        end
        
        subgraph "Manipulation Functions"
            subsample_smaller["subsample_smaller_vault()"]
            subsample_similar["subsample_similar()"]
            combine_vaults["combine_vaults()"]
        end
    end
    
    subgraph "3. Data Access (Dataset API)"
        VaultClass["Vault(rel_dir, vault_name, vault_uid)"]
        read["vault.read()"]
        buffer_sample["buffer.sample(state, key)"]
        TrajectoryBuffer["TrajectoryBufferState"]
    end
    
    subgraph "4. Environment Interaction (Environment API)"
        get_env["get_environment(source, env_name, scenario)"]
        BaseEnv["BaseEnvironment"]
        reset["env.reset(key)"]
        step["env.step(key, state, actions)"]
    end
    
    subgraph "5. Training Systems"
        System["Training System<br/>(TF2/JAX/PyTorch)"]
    end
    
    print_opts --> download
    HF --> download
    download --> LocalVault
    
    LocalVault --> describe_structure
    LocalVault --> describe_returns
    LocalVault --> describe_coverage
    LocalVault --> descriptive_summary
    
    LocalVault --> subsample_smaller
    LocalVault --> subsample_similar
    LocalVault --> combine_vaults
    
    subsample_smaller --> LocalVault
    subsample_similar --> LocalVault
    combine_vaults --> LocalVault
    
    LocalVault --> VaultClass
    VaultClass --> read
    read --> TrajectoryBuffer
    TrajectoryBuffer --> buffer_sample
    
    get_env --> BaseEnv
    BaseEnv --> reset
    BaseEnv --> step
    
    buffer_sample --> System
    reset --> System
    step --> System
```

**Sources:** [og_marl/vault_utils/download_vault.py:176-254](), [og_marl/vault_utils/analyse_vault.py:29-565](), [og_marl/vault_utils/subsample_smaller.py:151-216](), [og_marl/vault_utils/subsample_similar.py:119-200](), [og_marl/vault_utils/combine_vaults.py:88-122](), [examples/dataset_api_demo.ipynb:85-120]()

---

## Vault Utilities Module Structure

The `og_marl.vault_utils` module provides comprehensive dataset management capabilities. The following diagram maps the module's functional organization to specific code entities:

```mermaid
graph TB
    subgraph "og_marl.vault_utils"
        subgraph "download_vault.py"
            VAULT_INFO["VAULT_INFO<br/>Dictionary of URLs"]
            print_download_options["print_download_options()"]
            download_and_unzip_vault["download_and_unzip_vault()"]
            get_available_uids["get_available_uids()"]
            check_directory["check_directory_exists_and_not_empty()"]
        end
        
        subgraph "analyse_vault.py"
            describe_structure["describe_structure()"]
            describe_episode_returns["describe_episode_returns()"]
            describe_coverage["describe_coverage()"]
            descriptive_summary["descriptive_summary()"]
            
            calculate_returns["calculate_returns()"]
            get_saco["get_saco()"]
            get_average_oaco["get_average_oaco()"]
            
            plot_eps_returns_hist["plot_eps_returns_hist()"]
            plot_eps_returns_violin["plot_eps_returns_violin()"]
            plot_count_frequencies["plot_count_frequencies()"]
            compare_vaults_qq_plots["compare_vaults_qq_plots()"]
        end
        
        subgraph "subsample_smaller.py"
            subsample_smaller_vault["subsample_smaller_vault()"]
            get_length_start_end["get_length_start_end()"]
            select_episodes_uniformly["select_episodes_uniformly_up_to_n_transitions()"]
            stitch_vault_sampled["stitch_vault_from_sampled_episodes_()"]
        end
        
        subgraph "subsample_similar.py"
            subsample_similar["subsample_similar()"]
            get_episode_returns_and_term["get_episode_returns_and_term_idxes()"]
            sort_concat["sort_concat()"]
            get_idxes_of_similar["get_idxes_of_similar_subsets()"]
        end
        
        subgraph "combine_vaults.py"
            combine_vaults["combine_vaults()"]
            get_all_vaults["get_all_vaults()"]
            stitch_vault_many["stitch_vault_from_many()"]
        end
    end
    
    VAULT_INFO --> print_download_options
    VAULT_INFO --> download_and_unzip_vault
    
    describe_structure --> calculate_returns
    describe_episode_returns --> calculate_returns
    describe_episode_returns --> plot_eps_returns_hist
    describe_episode_returns --> plot_eps_returns_violin
    
    describe_coverage --> get_saco
    describe_coverage --> plot_count_frequencies
    
    descriptive_summary --> calculate_returns
    descriptive_summary --> get_saco
    descriptive_summary --> get_average_oaco
    descriptive_summary --> plot_eps_returns_hist
    
    subsample_smaller_vault --> get_length_start_end
    subsample_smaller_vault --> select_episodes_uniformly
    subsample_smaller_vault --> stitch_vault_sampled
    
    subsample_similar --> get_episode_returns_and_term
    subsample_similar --> sort_concat
    subsample_similar --> get_idxes_of_similar
    subsample_similar --> stitch_vault_sampled
    
    combine_vaults --> get_all_vaults
    combine_vaults --> stitch_vault_many
```

**Sources:** [og_marl/vault_utils/download_vault.py:23-276](), [og_marl/vault_utils/analyse_vault.py:15-568](), [og_marl/vault_utils/subsample_smaller.py:14-217](), [og_marl/vault_utils/subsample_similar.py:15-211](), [og_marl/vault_utils/combine_vaults.py:15-123]()

---

## Dataset API Core Classes

The Dataset API is built on Flashbax's `Vault` class, which provides JAX-native storage and sampling of experience data:

```mermaid
graph TB
    subgraph "flashbax.vault"
        Vault["Vault<br/>Class"]
        init_vault["__init__(vault_name, vault_uid, rel_dir)"]
        read["read() -> TrajectoryBufferState"]
        write["write(state) -> int"]
    end
    
    subgraph "flashbax.buffers.trajectory_buffer"
        make_trajectory_buffer["make_trajectory_buffer()"]
        TrajectoryBuffer["TrajectoryBuffer"]
        buffer_init["buffer.init(dummy_experience)"]
        buffer_add["buffer.add(state, experience)"]
        buffer_sample["buffer.sample(state, key)"]
    end
    
    subgraph "Data Structures"
        TrajectoryBufferState["TrajectoryBufferState<br/>.experience<br/>.current_index<br/>.is_full"]
        Experience["experience: Dict[str, Array]<br/>actions<br/>observations<br/>rewards<br/>terminals<br/>truncations<br/>infos"]
    end
    
    Vault --> init_vault
    init_vault --> read
    init_vault --> write
    
    read --> TrajectoryBufferState
    write --> TrajectoryBufferState
    
    make_trajectory_buffer --> TrajectoryBuffer
    TrajectoryBuffer --> buffer_init
    TrajectoryBuffer --> buffer_add
    TrajectoryBuffer --> buffer_sample
    
    buffer_init --> TrajectoryBufferState
    buffer_add --> TrajectoryBufferState
    buffer_sample --> TrajectoryBufferState
    
    TrajectoryBufferState --> Experience
```

**Sources:** [examples/dataset_api_demo.ipynb:85-120](), [examples/dataset_api_demo.ipynb:131-156](), [examples/dataset_api_demo.ipynb:394-449]()

---

## Data Format Conventions

All OG-MARL datasets follow a consistent format with standard keys and array shapes:

### Experience Dictionary Structure

| Key | Shape | Type | Description |
|-----|-------|------|-------------|
| `actions` | `(B, T, N)` or `(B, T, N, A)` | `int32` or `float32` | Agent actions (discrete or continuous) |
| `observations` | `(B, T, N, O)` | `float32` | Agent-local observations |
| `rewards` | `(B, T, N)` | `float32` | Per-agent rewards |
| `terminals` | `(B, T, N)` | `float32` | Episode termination flags (0 or 1) |
| `truncations` | `(B, T, N)` | `float32` | Episode truncation flags (0 or 1) |
| `infos` | `Dict[str, Array]` | Various | Additional environment-specific information |

**Dimension notation:**
- `B`: Batch dimension (typically 1 for stored trajectories)
- `T`: Time axis (number of timesteps)
- `N`: Number of agents
- `O`: Observation dimension
- `A`: Action dimension (for continuous actions)

### Common Info Keys

| Key | Typical Shape | Environments | Description |
|-----|---------------|--------------|-------------|
| `state` | `(B, T, S)` | Most | Global state information |
| `legals` | `(B, T, N, L)` | SMAC, Flatland | Legal action masks |
| `agent_qpos` | `(B, T, N, P)` | MAMuJoCo | Agent position information |
| `agent_qvel` | `(B, T, N, V)` | MAMuJoCo | Agent velocity information |

**Sources:** [examples/dataset_api_demo.ipynb:167-194](), [og_marl/vault_utils/analyse_vault.py:29-50]()

---

## Common Patterns and Conventions

### Vault Identification

Vaults are identified by three path components:

```python
# Structure: {rel_dir}/{vault_name}/{vault_uid}/
rel_dir = "vaults/og_marl/smac_v1"  # Relative directory
vault_name = "2s3z.vlt"              # Vault name (includes .vlt extension)
vault_uid = "Good"                   # Unique identifier (e.g., "Good", "Medium", "Poor")
```

This maps to the filesystem structure:
```
vaults/
└── og_marl/
    └── smac_v1/
        └── 2s3z.vlt/
            ├── Good/
            ├── Medium/
            └── Poor/
```

**Sources:** [examples/dataset_analysis_demo.ipynb:136-206]()

### Done Flags Handling

Many functions accept a `done_flags` parameter to handle different episode termination conventions:

```python
# Single terminal flag (most environments)
done_flags = ("terminals",)

# Combined terminal and truncation flags (Gymnasium-style)
done_flags = ("terminals", "truncations")
```

Functions that use this parameter include:
- `describe_structure()`
- `describe_episode_returns()`
- `descriptive_summary()`
- `calculate_returns()`
- `get_episode_returns_and_term_idxes()`

**Sources:** [og_marl/vault_utils/analyse_vault.py:29-50](), [og_marl/vault_utils/analyse_vault.py:237-291](), [og_marl/vault_utils/subsample_similar.py:29-60]()

### JAX Tree Operations

Experience dictionaries are JAX pytrees, enabling efficient tree-mapped operations:

```python
import jax

# Get shapes of all arrays in experience dictionary
shapes = jax.tree_map(lambda x: x.shape, experience)

# Extract first timestep from all arrays
first_timestep = jax.tree_map(lambda x: x[:, 0, ...], experience)

# Extract data from single agent
agent_0_data = jax.tree_map(lambda x: x[:, :, 0, ...], experience)
```

**Sources:** [examples/dataset_api_demo.ipynb:167-194](), [og_marl/vault_utils/analyse_vault.py:32-34]()

---

## Detailed API References

For comprehensive documentation of specific modules and functions, see the following subsections:

- **[Vault Utilities API](#7.1)** - Complete reference for `og_marl.vault_utils` module functions including `download_and_unzip_vault()`, `descriptive_summary()`, `subsample_smaller_vault()`, and more.

- **[Dataset API](#7.2)** - Flashbax `Vault` class reference, including initialization, reading, writing, and sampling operations.

- **[Environment API](#7.3)** - `get_environment()` factory function, `BaseEnvironment` interface specification, and common environment patterns.

**Sources:** [og_marl/vault_utils/download_vault.py:1-276](), [og_marl/vault_utils/analyse_vault.py:1-568](), [examples/dataset_api_demo.ipynb:1-650]()

---

