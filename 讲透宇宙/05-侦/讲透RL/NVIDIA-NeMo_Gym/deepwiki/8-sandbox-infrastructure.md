<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 8 Sandbox Infrastructure · fetched 2026-12-07 -->

# Sandbox Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/versions/latest/pages/about/concepts/key-terminology.mdx](fern/versions/latest/pages/about/concepts/key-terminology.mdx)
- [fern/versions/latest/pages/environment-tutorials/checkpointable-resources-server.mdx](fern/versions/latest/pages/environment-tutorials/checkpointable-resources-server.mdx)
- [fern/versions/latest/pages/infrastructure/sandbox/compose.mdx](fern/versions/latest/pages/infrastructure/sandbox/compose.mdx)
- [fern/versions/latest/pages/infrastructure/sandbox/index.mdx](fern/versions/latest/pages/infrastructure/sandbox/index.mdx)
- [fern/versions/latest/pages/infrastructure/sandbox/opensandbox.mdx](fern/versions/latest/pages/infrastructure/sandbox/opensandbox.mdx)
- [nemo_gym/sandbox/__init__.py](nemo_gym/sandbox/__init__.py)
- [nemo_gym/sandbox/adapters/docker_compose.py](nemo_gym/sandbox/adapters/docker_compose.py)
- [nemo_gym/sandbox/api.py](nemo_gym/sandbox/api.py)
- [nemo_gym/sandbox/config.py](nemo_gym/sandbox/config.py)
- [nemo_gym/sandbox/providers/__init__.py](nemo_gym/sandbox/providers/__init__.py)
- [nemo_gym/sandbox/providers/base.py](nemo_gym/sandbox/providers/base.py)
- [nemo_gym/sandbox/providers/opensandbox/configs/opensandbox.yaml](nemo_gym/sandbox/providers/opensandbox/configs/opensandbox.yaml)
- [nemo_gym/sandbox/providers/opensandbox/provider.py](nemo_gym/sandbox/providers/opensandbox/provider.py)
- [nemo_gym/server_runtime/owned_sandboxes.py](nemo_gym/server_runtime/owned_sandboxes.py)
- [resources_servers/swebench/sandbox_session_checkpoints.py](resources_servers/swebench/sandbox_session_checkpoints.py)
- [resources_servers/swebench/testing/checkpoint_conformance.py](resources_servers/swebench/testing/checkpoint_conformance.py)
- [resources_servers/swebench/tests/test_sandbox_session_checkpoints.py](resources_servers/swebench/tests/test_sandbox_session_checkpoints.py)
- [tests/unit_tests/sandbox/test_opensandbox_provider.py](tests/unit_tests/sandbox/test_opensandbox_provider.py)
- [tests/unit_tests/sandbox/test_opensandbox_sidecars.py](tests/unit_tests/sandbox/test_opensandbox_sidecars.py)
- [tests/unit_tests/sandbox/test_sandbox.py](tests/unit_tests/sandbox/test_sandbox.py)
- [tests/unit_tests/sandbox/test_sandbox_sidecars.py](tests/unit_tests/sandbox/test_sandbox_sidecars.py)
- [tests/unit_tests/server_runtime/test_checkpoint_sandbox.py](tests/unit_tests/server_runtime/test_checkpoint_sandbox.py)
- [tests/unit_tests/server_runtime/test_owned_sandboxes.py](tests/unit_tests/server_runtime/test_owned_sandboxes.py)
- [tests/unit_tests/test_public_api_facades.py](tests/unit_tests/test_public_api_facades.py)

</details>



The sandbox infrastructure in NeMo Gym provides a provider-neutral abstraction layer designed to securely isolate agent actions, tool executions, and verifier evaluations [fern/versions/latest/pages/infrastructure/sandbox/index.mdx:7-17](). By separating the execution harness from the underlying runtime engine—whether local containers, HPC nodes, or Kubernetes clusters—the sandbox system ensures consistent environment configuration, reproducible task execution, and robust resource accounting.

Sources: `[fern/versions/latest/pages/infrastructure/sandbox/index.mdx:7-17]()`, `[nemo_gym/sandbox/api.py:1-62]()`

---

## 8.1 Sandbox API and Ownership Model

The programmatic interface to the sandbox layer centers around two core facade classes: `AsyncSandbox` for asynchronous codebases (such as FastAPI servers and async agents) and `Sandbox` for synchronous harnesses [fern/versions/latest/pages/infrastructure/sandbox/index.mdx:87-92](). Configurations are expressed using structured schemas like `SandboxSpec` and `SandboxResources`, which define container image references, time-to-live (`ttl_s`), working directories, explicit file injections, and compute quotas (`cpu`, `memory_mib`, `disk_gib`, `gpu`) [fern/versions/latest/pages/infrastructure/sandbox/index.mdx:91-95](). 

Resource ownership and lifecycle coordination are managed via `OwnedSandboxes`, supporting lease renewals, ownership transfer semantics, and explicit attribution tagging [nemo_gym/sandbox/api.py:1-62](). Network rules and scopes (`SandboxAccess`) restrict inter-container and external connectivity during episode rollouts.

For details, see [Sandbox API and Ownership Model](#8.1).

Title: "Sandbox API and Facade Architecture"
```mermaid
graph TD
    UserCode["Client / Agent Server"] -->|Calls| AsyncSandbox["AsyncSandbox (nemo_gym.sandbox.AsyncSandbox)"]
    UserCode -->|Calls| SyncSandbox["Sandbox (nemo_gym.sandbox.Sandbox)"]
    AsyncSandbox -->|Delegates to| Provider["SandboxProvider Protocol"]
    SyncSandbox -->|Wraps & runs in event loop| AsyncSandbox
    Provider -->|Instantiates| SandboxHandle["SandboxHandle"]
    SandboxSpec["SandboxSpec"] -->|Configures| AsyncSandbox
    SandboxResources["SandboxResources"] -->|Allocates| SandboxSpec
    
    subclass AsyncSandbox,SyncSandbox,SandboxProvider,SandboxSpec,SandboxResources,SandboxHandle code-entity;
```

Sources: `[fern/versions/latest/pages/infrastructure/sandbox/index.mdx:87-95]`, `[nemo_gym/sandbox/api.py:1-62]()`

---

## 8.2 Sandbox Providers

NeMo Gym uses a modular provider registry (`create_provider`, `get_provider_class`, `register_provider`) to map provider-neutral requests onto specific execution backends [nemo_gym/sandbox/providers/__init__.py:15-70](). 

Supported provider implementations include:
- **`OpenSandboxProvider`**: Kubernetes-backed remote execution via the OpenSandbox SDK, utilized in distributed large-scale evaluation setups like SWE-bench [fern/versions/latest/pages/infrastructure/sandbox/opensandbox.mdx:7-12]().
- **`DockerProvider` & `DockerCompose`**: Local container and multi-service orchestration for development and CI pipelines [fern/versions/latest/pages/infrastructure/sandbox/index.mdx:63-68]().
- **`ApptainerProvider`**: High-performance container execution for HPC environments [fern/versions/latest/pages/infrastructure/sandbox/index.mdx:51-56]().
- **`E2BProvider`**: Cloud-managed secure sandboxes [fern/versions/latest/pages/infrastructure/sandbox/index.mdx:45-50]().
- **`LocalProvider` & `BubblewrapProvider`**: Lightweight process and namespace isolation without full container images [fern/versions/latest/pages/infrastructure/sandbox/index.mdx:57-67]().

Provider resolution handles configuration merging via OmegaConf, capability probing (`SandboxCapabilities`), and leasing policies.

For details, see [Sandbox Providers](#8.2).

Title: "Sandbox Provider Registry and Implementations"
```mermaid
graph TD
    Config["SandboxConfig / OmegaConf"] -->|Resolves configuration| Registry["sandbox.providers.registry"]
    Registry -->|Calls create_provider()| BaseProto["SandboxProvider Protocol (nemo_gym.sandbox.providers.SandboxProvider)"]
    
    BaseProto --> OpenSandbox["OpenSandboxProvider (opensandbox.provider.OpenSandboxProvider)"]
    BaseProto --> Docker["DockerProvider (docker.provider.DockerProvider)"]
    BaseProto --> Apptainer["ApptainerProvider (apptainer.provider.ApptainerProvider)"]
    BaseProto --> Local["LocalProvider (local.provider.LocalProvider)"]
    BaseProto --> E2B["E2BProvider (e2b.provider.E2BProvider)"]

    OpenSandbox --> K8s["Kubernetes Cluster Pods"]
    Docker --> DockerDaemon["Local Docker Daemon"]
    Apptainer --> HPCNode["HPC Slurm Node"]

    subclass Registry,OpenSandbox,Docker,Apptainer,Local,E2B code-entity;
```

Sources: `[nemo_gym/sandbox/providers/__init__.py:15-70]`, `[fern/versions/latest/pages/infrastructure/sandbox/index.mdx:45-68]`, `[fern/versions/latest/pages/infrastructure/sandbox/opensandbox.mdx:7-12]()`

---

## 8.3 Compose, Sidecars and Sandbox Snapshots

Advanced isolation and multi-container topologies are managed through specialized orchestration adapters. `AsyncSandboxCompose` coordinates multi-service Compose files, mapping service definitions to underlying container specs while preserving network rules and shared volumes [nemo_gym/sandbox/adapters/docker_compose.py:100-130]().

Key advanced features include:
- **Sidecars**: Secondary containers (`SandboxSidecarSpec`) tied to a primary sandbox lifecycle, accessed via `AsyncSandbox.sidecar(name)` [fern/versions/latest/pages/about/concepts/key-terminology.mdx:64-65]() and managed in placement groups [nemo_gym/sandbox/providers/base.py:147-150]().
- **PTY Sessions**: Interactive shell execution and stream reading through `SandboxPty` and `SandboxPtySession` [nemo_gym/sandbox/api.py:170-178]().
- **Snapshots and Checkpoints**: Fast state capture, export, commit, and restore (`snapshot()`, `create_from_snapshot()`) utilized for partial-rollout rollbacks and resume-in-place training loops [tests/unit_tests/server_runtime/test_checkpoint_sandbox.py:54-172]().

For details, see [Compose, Sidecars and Sandbox Snapshots](#8.3).

Sources: `[nemo_gym/sandbox/adapters/docker_compose.py:100-130]`, `[nemo_gym/sandbox/api.py:170-178]`, `[fern/versions/latest/pages/about/concepts/key-terminology.mdx:64-65]`, `[tests/unit_tests/server_runtime/test_checkpoint_sandbox.py:54-172]()`

---

