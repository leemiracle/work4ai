<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · extra page Plugin Loader, Isolation & Dependency Management · fetched 2026-11-19 -->

# Plugin Loader, Isolation & Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/channel/matrix/README.md](plugins/channel/matrix/README.md)
- [plugins/channel/matrix/qwenpaw_channel_matrix/platform.py](plugins/channel/matrix/qwenpaw_channel_matrix/platform.py)
- [plugins/channel/matrix/qwenpaw_channel_matrix/state.py](plugins/channel/matrix/qwenpaw_channel_matrix/state.py)
- [pyproject.toml](pyproject.toml)
- [src/qwenpaw/plugins/channel_adapter.py](src/qwenpaw/plugins/channel_adapter.py)
- [src/qwenpaw/plugins/dependency_gate.py](src/qwenpaw/plugins/dependency_gate.py)
- [src/qwenpaw/plugins/dependency_transaction.py](src/qwenpaw/plugins/dependency_transaction.py)
- [src/qwenpaw/plugins/dependency_upgrade.py](src/qwenpaw/plugins/dependency_upgrade.py)
- [src/qwenpaw/plugins/dependency_usage.py](src/qwenpaw/plugins/dependency_usage.py)
- [src/qwenpaw/plugins/execution/dependencies.py](src/qwenpaw/plugins/execution/dependencies.py)
- [src/qwenpaw/plugins/execution/process.py](src/qwenpaw/plugins/execution/process.py)
- [src/qwenpaw/plugins/execution/worker.py](src/qwenpaw/plugins/execution/worker.py)
- [src/qwenpaw/plugins/execution_backend.py](src/qwenpaw/plugins/execution_backend.py)
- [src/qwenpaw/plugins/loader.py](src/qwenpaw/plugins/loader.py)
- [src/qwenpaw/plugins/module_isolation.py](src/qwenpaw/plugins/module_isolation.py)
- [src/qwenpaw/plugins/official_execution_context.py](src/qwenpaw/plugins/official_execution_context.py)
- [src/qwenpaw/plugins/python_backend.py](src/qwenpaw/plugins/python_backend.py)
- [src/qwenpaw/plugins/validation.py](src/qwenpaw/plugins/validation.py)
- [src/qwenpaw/plugins/wheel_additions.py](src/qwenpaw/plugins/wheel_additions.py)
- [tests/unit/channels/test_channel_host.py](tests/unit/channels/test_channel_host.py)
- [tests/unit/channels/test_matrix.py](tests/unit/channels/test_matrix.py)
- [tests/unit/channels/test_matrix_recovery.py](tests/unit/channels/test_matrix_recovery.py)
- [tests/unit/channels/test_matrix_state.py](tests/unit/channels/test_matrix_state.py)
- [tests/unit/plugins/test_loader_dep_probing.py](tests/unit/plugins/test_loader_dep_probing.py)
- [tests/unit/plugins/test_manifest_dependencies.py](tests/unit/plugins/test_manifest_dependencies.py)
- [tests/unit/plugins/test_plugin_namespace_isolation.py](tests/unit/plugins/test_plugin_namespace_isolation.py)
- [tests/unit/plugins/test_plugin_process.py](tests/unit/plugins/test_plugin_process.py)
- [website/public/docs/channels.en.md](website/public/docs/channels.en.md)
- [website/public/docs/channels.zh.md](website/public/docs/channels.zh.md)

</details>



## Purpose and Scope

This page documents the backend plugin runtime internals of QwenPaw. It details the mechanisms responsible for discovering plugin manifests, enforcing module namespace isolation (`plugin_<id>`), coordinating shared dependencies through `DependencyGate` and execution snapshots, applying safe local wheel additions, handling cross-process installation advisory locks, managing isolated execution processes/workers, and executing hot reloads with failure recovery.

---

## 1. Plugin Discovery and Manifest Resolution

The `PluginLoader` class orchestrates the discovery, validation, and loading of backend plugins from configured directories [src/qwenpaw/plugins/loader.py:2-20](). Discovery begins by scanning designated plugin search paths for a `plugin.json` file. Path traversal attacks are mitigated using an absolute path validation guard [src/qwenpaw/plugins/loader.py:176-212]():

```python
def resolved_plugin_manifest_path(source_dir: Path) -> Path:
    ...
```

The function `resolved_plugin_manifest_path` resolves the absolute path of `plugin.json`, normalizes cases, and checks via `os.path.commonpath` that the resolved manifest remains strictly inside `source_dir`, raising `ValueError` if path escape is detected [src/qwenpaw/plugins/loader.py:176-212]().

Once discovered, the manifest is parsed into a `PluginManifest` structure [src/qwenpaw/plugins/loader.py:148-154](). `PluginLoader` then probes incoming plugin code and evaluates local environment readiness before activation [src/qwenpaw/plugins/loader.py:140-146]().

Title: Plugin Discovery to Code Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Plugin Discovery Engine"] --> B["Manifest Path Validator"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C["PluginLoader (src/qwenpaw/plugins/loader.py)"] --> D["resolved_plugin_manifest_path()"]
        D --> E["PluginManifest (src/qwenpaw/plugins/architecture.py)"]
    end

    A -.-> C
    B -.-> D

    style NaturalLanguage fill:none,stroke:#000,stroke-width:1px
    style CodeSpace fill:none,stroke:#000,stroke-width:1px
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [src/qwenpaw/plugins/loader.py:2-20](), [src/qwenpaw/plugins/loader.py:140-212]()

---

## 2. Per-Plugin Namespace Isolation (`plugin_<id>`)

To prevent module collisions when multiple plugins ship with common top-level filenames (e.g., `utils.py`, `models.py`, `router.py`), QwenPaw implements a per-plugin import isolation layer [src/qwenpaw/plugins/module_isolation.py:2-54](). 

### Architecture and Data Flow

Title: Module Namespace Isolation Data Flow
```mermaid
graph TD
    A["PluginModuleExecution"] -->|Calls| B["PluginNamespaceFinder"]
    B -->|Intercepts| C["__builtins__.__import__"]
    C -->|Probes Plugin Directory| D{"Found Locally?"}
    D -->|Yes| E["Import as plugin_<id>.<name>"]
    D -->|No| F["Fall through to sys.meta_path / stdlib"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```

Under this architecture:
- `build_plugin_builtins` constructs a private `__builtins__` dictionary where `__import__` checks the plugin's local directory before consulting the global interpreter scope [src/qwenpaw/plugins/module_isolation.py:2-22]().
- `PluginNamespaceFinder` acts as a `sys.meta_path` hook ensuring modules imported under `plugin_<id>.*` execute with the appropriate isolated builtins, supporting nested and function-level bare imports [src/qwenpaw/plugins/module_isolation.py:19-23]().
- Bytecode caches are managed and selectively discarded via `clear_plugin_bytecode` to prevent stale timestamps from persisting across reloads [src/qwenpaw/plugins/module_isolation.py:84-170]().

Sources: [src/qwenpaw/plugins/module_isolation.py:2-170]()

---

## 3. Dependency Gate, Snapshots and Wheel Additions

Plugin dependency declarations combine requirements from `plugin.json` and local `requirements.txt` files [src/qwenpaw/plugins/dependency_gate.py:128-156](). 

### Dependency Gate Evaluation Flow

Title: Dependency Evaluation and Concurrency Control Mapping
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        W1["Dependency Gate"] --> X1["Dependency Snapshot"]
        X1 --> Y1["Install Lock"]
    end

    subgraph CodeSpace["Code Entity Space"]
        W2["DependencyGate (src/qwenpaw/plugins/dependency_gate.py)"] --> X2["DependencySnapshot"]
        X2 --> Y2["plugin_install_lock (src/qwenpaw/plugins/install_lock.py)"]
    end

    W1 -.-> W2
    X1 -.-> X2
    Y1 -.-> Y2

    style NaturalLanguage fill:none,stroke:#000,stroke-width:1px
    style CodeSpace fill:none,stroke:#000,stroke-width:1px
    style W1 fill:#fff,stroke:#000,stroke-width:1px
    style X1 fill:#fff,stroke:#000,stroke-width:1px
    style Y1 fill:#fff,stroke:#000,stroke-width:1px
    style W2 fill:#fff,stroke:#000,stroke-width:1px
    style X2 fill:#fff,stroke:#000,stroke-width:1px
    style Y2 fill:#fff,stroke:#000,stroke-width:1px
```

### Key Subsystems:
- **`DependencyGate`**: Evaluates whether plugin requirements are met by the current environment and whether installation actions are authorized [src/qwenpaw/plugins/dependency_gate.py:200-208]().
- **Static Probing**: Helper functions such as `_is_requirement_satisfied` and `_find_unsatisfied_dependencies` verify package versions via metadata (dist-info) or fallback import probes (vital for frozen desktop distributions) [tests/unit/plugins/test_loader_dep_probing.py:100-188]().
- **Wheel Additions**: The `wheel_additions` module validates trusted local `.whl` files against supplied SHA-256 hashes, unpacks archive contents within security and size bounds (`_MAX_WHEEL_UNPACKED_BYTES = 512 * 1024 * 1024`), validates `RECORD` file integrity, and binds python executable scripts correctly across platforms [src/qwenpaw/plugins/wheel_additions.py:34-162]().

Sources: [tests/unit/plugins/test_loader_dep_probing.py:100-188](), [src/qwenpaw/plugins/dependency_gate.py:128-208](), [src/qwenpaw/plugins/wheel_additions.py:34-196]()

---

## 4. Install Locks and Concurrency Control

To prevent multiple backend worker processes or threads from concurrently executing `pip install` into a shared site-packages directory—which can cause race conditions, out-of-memory errors, or corrupted `.dist-info` metadata—QwenPaw implements a cross-process advisory lock [plugins/channel/matrix/qwenpaw_channel_matrix/state.py:15]().

The `plugin_install_lock` context manager uses OS-specific primitives:
- **POSIX Systems**: Uses `fcntl.flock` with `LOCK_EX` on the lock file descriptor.
- **Windows Systems**: Uses `msvcrt.locking` with `LK_NBLCK`.

If a peer process holds the lock, the acquirer retries at fixed intervals (`_RETRY_INTERVAL_SECONDS`) up to a specified timeout. If acquisition fails or times out, the writing body is prevented from executing, failing closed to maintain environment integrity.

Sources: [plugins/channel/matrix/qwenpaw_channel_matrix/state.py:15](), [src/qwenpaw/plugins/loader.py:2-20]()

---

## 5. Execution Processes and Workers

Plugins run in isolated contexts or dedicated worker scripts when dealing with heavy dependency provisioning or process-level sandboxing. 

Managed backends under process supervisors interact with dedicated dependency workers via explicit transaction logs and JSON operation manifests (`operation.json`). When shared dependency environments require updates or repairs, the runtime halts dependent execution gracefully, outputs precise CLI maintenance commands (e.g., executing dependency workers under the isolated python runtime), and resumes supervisor control only after transactions complete successfully.

Sources: [src/qwenpaw/plugins/loader.py:2-20]()

---

## 6. Lifecycle Reload and Failure Recovery

The `PluginLifecycle` engine manages the state machine of loaded plugins, handling transitions, hot reloads, unloads, and recovery [src/qwenpaw/plugins/loader.py:48-57]().

- **Quiescence Budgets**: Unload operations use `await_with_budget` to ensure background workers and active event handlers shut down cleanly within bounded time limits before state eviction [src/qwenpaw/plugins/loader.py:48-57]().
- **Reload Reports**: Hot-reload sequences produce `ReloadReport` and `UnloadReport` instances detailing modified sources, re-registered handlers, and cleanup statuses [src/qwenpaw/plugins/loader.py:48-57]().
- **Failure Recovery**: If a plugin fails during registration or initialization, the loader isolates the failure, unregisters partial namespace allocations, preserves error diagnostics in transaction logs, and prevents corrupted runtime states from impacting core agent operations.

Sources: [src/qwenpaw/plugins/loader.py:48-57]()

---

