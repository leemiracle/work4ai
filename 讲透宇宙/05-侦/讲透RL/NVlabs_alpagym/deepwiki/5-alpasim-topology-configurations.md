<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · page 5 AlpaSim Topology Configurations · fetched 2026-12-07 -->

# AlpaSim Topology Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/alpasim_configs/pyproject.toml](packages/alpasim_configs/pyproject.toml)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/__init__.py](packages/alpasim_configs/src/alpagym_alpasim_configs/__init__.py)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/__init__.py](packages/alpasim_configs/src/alpagym_alpasim_configs/configs/__init__.py)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_4gpu.yaml](packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_4gpu.yaml)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml](packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu1.yaml](packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu1.yaml)
- [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu_id3.yaml](packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu_id3.yaml)

</details>



The `alpasim_configs` package provides the static configuration files required to define the resource allocation and service placement for AlpaSim within the AlpaGym environment. These configurations determine how many GPUs are assigned to specific simulation tasks (rendering, physics, etc.) and define the concurrent rollout capacity for the runtime data plane.

## Package Architecture

The `alpagym-alpasim-configs` package is structured as a Hydra configuration plugin. It registers its internal `configs` directory with the AlpaSim Wizard via entry points, allowing the Wizard to discover these topologies during the setup phase of a rollout session.

### Entry Point Registration
The package uses `setuptools` entry points to expose the YAML configurations to the AlpaSim system:
*   **Group**: `alpasim.configs` [packages/alpasim_configs/pyproject.toml:20-21]()
*   **Module**: `alpagym_alpasim_configs.configs` [packages/alpasim_configs/pyproject.toml:21-21]()

### Data Flow: Config to Service Placement
The following diagram illustrates how the YAML topology files map logical AlpaSim services to physical hardware resources.

**Topology Mapping Overview**
```mermaid
graph TD
    subgraph "YAML Configuration File"
        YAML_DEFS["defines (Cache Sizes)"]
        YAML_SRV["services (Resource Assignment)"]
        YAML_RT["runtime (Capacity Planning)"]
    end

    subgraph "AlpaSim Service Placement"
        RENDER["Renderer Service"]
        PHYS["Physics Service"]
        CTRL["Controller Service"]
        TRAFF["TrafficSim Service"]
    end

    YAML_SRV -->|"gpus: [id]"| RENDER
    YAML_SRV -->|"gpus: [id]"| PHYS
    YAML_SRV -->|"replicas_per_container"| CTRL
    YAML_RT -->|"n_concurrent_rollouts"| RENDER
    YAML_RT -->|"n_concurrent_rollouts"| PHYS
```
Sources: [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_4gpu.yaml:4-47](), [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:4-47]()

## Topology Variants

AlpaGym provides four standard topology configurations to support different hardware environments, ranging from single-GPU development machines to full 8-GPU nodes.

### 1. Single GPU Topologies
These configurations are designed for local development or constrained environments where only one GPU is available for the entire simulation stack.

*   **`alpagym_gpu1.yaml`**: Targets physical GPU ID 1. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu1.yaml:1-52]()
*   **`alpagym_gpu_id3.yaml`**: Targets physical GPU ID 3. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu_id3.yaml:1-52]()

| Service | GPU Assignment | Replicas | Concurrent Rollouts | Total Capacity |
| :--- | :--- | :--- | :--- | :--- |
| `renderer` | `[1]` or `[3]` | 1 | 4 | 4 |
| `physics` | `[1]` or `[3]` | 1 | 4 | 4 |
| `controller` | `null` (CPU) | 2 | 2 | 4 |
| `trafficsim` | `[1]` or `[3]` | 1 | N/A | `skip: true` |

Sources: [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu1.yaml:8-51](), [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu_id3.yaml:8-51]()

### 2. Multi-GPU Topologies
These configurations are optimized for high-throughput training on multi-GPU nodes (e.g., DGX).

*   **`alpagym_4gpu.yaml`**: Assigns physical GPUs 4, 5, 6, and 7 to AlpaSim. This is typically used in split-node scenarios where the policy/inference engine occupies the first 4 GPUs. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_4gpu.yaml:2-20]()
*   **`alpagym_8gpu.yaml`**: Assigns all 8 GPUs (0-7) to AlpaSim. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:2-20]()

| Configuration | Renderer GPUs | Physics GPUs | Controller Replicas | Total Capacity |
| :--- | :--- | :--- | :--- | :--- |
| **4-GPU** | `[4, 5, 6, 7]` | `[4, 5, 6, 7]` | 6 | 12 |
| **8-GPU** | `[0-7]` | `[0-7]` | 12 | 24 |

Sources: [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_4gpu.yaml:30-47](), [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:30-47]()

## Configuration Schema Detail

The YAML files are structured into three primary blocks that the AlpaSim Wizard parses:

### `defines`
Sets global parameters for the simulation engine.
*   `nre_cache_size`: Set to 16 across all topologies to manage memory for the Neural Rendering Engine. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:5-5]()
*   `physics_cache_size`: Set to 16 to manage state caching for physics steps. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:6-6]()

### `services`
Defines the deployment of the gRPC microservices.
*   `renderer` & `physics`: Assigned specific GPU IDs. `OMP_NUM_THREADS=1` is set to prevent CPU oversubscription. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:9-21]()
*   `controller`: A CPU-bound service. The number of `replicas_per_container` is scaled based on the total GPU count to ensure the controller doesn't become a bottleneck for the renderers. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:22-25]()
*   `driver`: Set to `null` or configured with `external_dynamic` in AlpaGym runs, as the AlpaGym `EgodriverService` takes over vehicle control. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_gpu1.yaml:16-18]()

### `runtime`
Calculates the effective throughput of the system.
*   **Capacity Formula**: `Total Capacity = nr_gpus * replicas_per_container * n_concurrent_rollouts`. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:33-33]()
*   **`endpoints`**: Specifies whether a service is active (`skip: false`) or bypassed (`skip: true`). In all AlpaGym topologies, `trafficsim` is currently skipped. [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:45-46]()

**Entity Association: Config to Runtime Capacity**
```mermaid
classDiagram
    class TopologyYAML {
        +defines.nre_cache_size
        +services.renderer.gpus
        +services.controller.replicas_per_container
        +runtime.endpoints.renderer.n_concurrent_rollouts
    }
    class AlpaSimWizard {
        +discover_configs()
        +launch_services()
    }
    class RuntimeCapacity {
        +total_slots
    }

    TopologyYAML --|> AlpaSimWizard : "Loaded via alpasim.configs entrypoint"
    AlpaSimWizard --|> RuntimeCapacity : "Calculates capacity via Formula"
```
Sources: [packages/alpasim_configs/pyproject.toml:20-21](), [packages/alpasim_configs/src/alpagym_alpasim_configs/configs/topology/alpagym_8gpu.yaml:33-40]()

---

