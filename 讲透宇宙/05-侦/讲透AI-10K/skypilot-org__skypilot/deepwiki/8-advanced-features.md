<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 8 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/adaptors/slurm.py](sky/adaptors/slurm.py)
- [sky/clouds/slurm.py](sky/clouds/slurm.py)
- [sky/provision/slurm/instance.py](sky/provision/slurm/instance.py)
- [sky/provision/slurm/utils.py](sky/provision/slurm/utils.py)
- [sky/templates/slurm-ray.yml.j2](sky/templates/slurm-ray.yml.j2)
- [sky/utils/resource_checker.py](sky/utils/resource_checker.py)
- [sky/workspaces/constants.py](sky/workspaces/constants.py)
- [sky/workspaces/core.py](sky/workspaces/core.py)
- [tests/unit_tests/test_sky/adaptors/test_slurm_adaptor.py](tests/unit_tests/test_sky/adaptors/test_slurm_adaptor.py)
- [tests/unit_tests/test_sky/clouds/test_slurm.py](tests/unit_tests/test_sky/clouds/test_slurm.py)
- [tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/basic.sh](tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/basic.sh)
- [tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/containers.sh](tests/unit_tests/test_sky/clouds/testdata/slurm_sbatch/containers.sh)
- [tests/unit_tests/test_sky/provision/slurm/test_sbatch_config.py](tests/unit_tests/test_sky/provision/slurm/test_sbatch_config.py)
- [tests/unit_tests/test_sky/provision/slurm/test_slurm_utils.py](tests/unit_tests/test_sky/provision/slurm/test_slurm_utils.py)
- [tests/unit_tests/test_sky/test_cli_workspace.py](tests/unit_tests/test_sky/test_cli_workspace.py)
- [tests/unit_tests/test_sky/users/test_preferred_workspace_endpoints.py](tests/unit_tests/test_sky/users/test_preferred_workspace_endpoints.py)
- [tests/unit_tests/test_sky/utils/test_resource_checker.py](tests/unit_tests/test_sky/utils/test_resource_checker.py)
- [tests/unit_tests/test_sky/workspaces/test_resolve_workspace_for_user.py](tests/unit_tests/test_sky/workspaces/test_resolve_workspace_for_user.py)
- [tests/unit_tests/test_sky/workspaces/test_workspace_management.py](tests/unit_tests/test_sky/workspaces/test_workspace_management.py)

</details>



SkyPilot provides advanced capabilities for integrating with on-premises infrastructure, managing persistent storage, and enforcing administrative governance. These features extend SkyPilot's multi-cloud orchestration to private clusters and specialized storage backends.

## Slurm Integration

SkyPilot supports [Slurm](https://slurm.schedmd.com/) as a first-class backend, allowing users to submit jobs to high-performance computing (HPC) clusters using the same YAML interface used for public clouds.

The integration is implemented via the `Slurm` cloud class `[sky/clouds/slurm.py:32-35]()` and a dedicated `SlurmClient` `[sky/adaptors/slurm.py:104-117]()` that communicates with the cluster's login node via SSH.

### Key Capabilities
*   **Automatic Provisioning**: SkyPilot generates `sbatch` scripts `[sky/provision/slurm/instance.py:162-178]()` and handles job submission, monitoring, and cleanup via `_wait_for_job_nodes` `[sky/provision/slurm/instance.py:180-186]()`.
*   **GPU Resolution**: It automatically maps SkyPilot resource requests (e.g., `H100:8`) to Slurm GRES strings (e.g., `gpu:h100:8`) by querying node information via `get_gpu_type_and_count` `[sky/provision/slurm/utils.py:65-74]()`.
*   **Container Support**: Integration with the NVIDIA Pyxis plugin allows running tasks inside Enroot containers `[sky/clouds/slurm.py:56-60]()`. The `check_pyxis_enabled` utility verifies this capability `[sky/provision/slurm/utils.py:180-185]()`.
*   **Resource Management**: It supports custom `sbatch_options` defined in `~/.sky/config.yaml` `[sky/provision/slurm/instance.py:59-68]()`, while protecting critical fields like `job-name` and `nodes` `[sky/provision/slurm/instance.py:45-56]()`.

For details, see [Slurm Integration](#8.1).

### Slurm Execution Architecture
The diagram below shows how SkyPilot abstracts Slurm's `sbatch` and `sinfo` commands into the standard Cloud provider interface.

```mermaid
graph TD
    subgraph "SkyPilot_Client_Space"
        A["Task YAML"] --> B["Slurm_Cloud_Class (sky/clouds/slurm.py)"]
        B --> C["SlurmClient (sky/adaptors/slurm.py)"]
    end

    subgraph "Slurm_Cluster_Space"
        C -- "SSH / sbatch" --> D["Login_Node"]
        D -- "squeue / sinfo" --> E["Slurm_Controller (slurmctld)"]
        E --> F["Compute_Node_1"]
        E --> G["Compute_Node_2"]
    end

    subgraph "Code_Entities"
        C -- "info_nodes()" --> H["NodeInfo_NamedTuple"]
        B -- "provision()" --> I["_build_sbatch_directives (sky/provision/slurm/instance.py)"]
    end
```
**Sources:** `[sky/clouds/slurm.py:32-35]()`, `[sky/adaptors/slurm.py:104-117]()`, `[sky/provision/slurm/instance.py:162-178]()`.

---

## SSH Node Pools and On-Premises Clusters

SkyPilot allows users to treat a collection of existing machines as a resource pool. This is particularly useful for on-premises servers or static VM instances that do not have a cloud-native autoscaling API.

*   **Static Infrastructure**: Users provide a list of IP addresses and SSH credentials.
*   **Kubernetes Bridge**: For on-premises clusters, SkyPilot often uses a lightweight Kubernetes overlay to manage container orchestration and resource scheduling on top of the SSH nodes.
*   **Hybrid Cloud**: These pools can be mixed with public cloud resources in the same SkyPilot environment.

For details, see [SSH Node Pools and On-Premises Clusters](#8.2).

---

## Workspaces and Multi-Tenancy

To support teams and organizations, SkyPilot includes a workspace system that provides isolation and resource management for multiple users.

*   **Isolation**: Tasks, clusters, and storage are scoped to specific workspaces.
*   **RBAC Integration**: Administrators can define `allowed_users` `[sky/workspaces/core.py:34-65]()` and restrict resource types per workspace.
*   **Concurrency Control**: Workspace updates are protected by a `filelock` at `skypilot_config.get_skypilot_config_lock_path()` to prevent race conditions `[sky/workspaces/core.py:125-143]()`.
*   **Validation**: The `_validate_workspace_config` function ensures workspace definitions adhere to the system schema `[sky/workspaces/core.py:153-168]()`.

For details, see [Workspaces and Multi-Tenancy](#8.3).

### Workspace Configuration Flow
This diagram maps the natural language "Workspace Update" to the code entities that manage the state.

```mermaid
graph TD
    subgraph "User_Interface"
        CLI["sky workspace update"] --> SDK["update_workspace (sky/workspaces/core.py)"]
    end

    subgraph "Concurrency_and_State"
        SDK --> LOCK["FileLock (_WORKSPACE_CONFIG_LOCK_TIMEOUT_SECONDS)"]
        LOCK --> MOD["_update_workspaces_config"]
        MOD --> SCHEMA["validate_schema (sky/utils/common_utils.py)"]
        SCHEMA --> DISK["skypilot_config (YAML)"]
    end

    subgraph "Validation_Logic"
        MOD --> CHECK["check_no_active_resources_for_workspaces (sky/utils/resource_checker.py)"]
    end
```
**Sources:** `[sky/workspaces/core.py:109-143]()`, `[sky/workspaces/core.py:153-168]()`, `[sky/utils/resource_checker.py:37-58]()`.

---

## Volumes

The `Volume` abstraction provides high-performance persistent storage that exists independently of the lifecycle of any specific task or cluster.

| Feature | Persistent Volumes | Ephemeral Volumes |
| :--- | :--- | :--- |
| **Lifecycle** | Independent (managed via `sky volumes`) | Bound to cluster lifecycle |
| **Creation** | `sky volumes apply` | Automatic in Task YAML |
| **Backends** | Kubernetes PVC, RunPod Network Volume | Local SSD, Cloud-specific disk |
| **Multi-node** | Supported (ReadWriteMany) | Node-local |

SkyPilot manages the volume lifecycle, tracking state changes and ensuring resources are provisioned correctly on the target cloud backend.

For details, see [Volumes](#8.4).

---

## Admin Policies and Governance

SkyPilot includes a policy framework that allows administrators to intercept and modify resource requests before they are executed. This is essential for enforcing governance in shared environments.

*   **Mutation Hooks**: Policies use `MutateJobRequest` and `MutateClusterConfig` hooks to inject labels, enforce GPU quotas, or override default regions.
*   **Resource Constraints**: Prevent users from launching expensive instances without approval or outside of specific business hours.
*   **Governance**: Automatically inject mandatory security tags or network configurations into every cluster launch.

For details, see [Admin Policies and Governance](#8.5).

---
**Sources:**
*   Slurm: `[sky/clouds/slurm.py:32-72]()`, `[sky/adaptors/slurm.py:104-168]()`, `[sky/provision/slurm/instance.py:45-109]()`, `[sky/provision/slurm/utils.py:65-74]()`.
*   Workspaces: `[sky/workspaces/core.py:67-156]()`, `[sky/utils/resource_checker.py:37-58]()`.
*   Check & Summary: `[sky/utils/resource_checker.py:16-35]()`.

---

