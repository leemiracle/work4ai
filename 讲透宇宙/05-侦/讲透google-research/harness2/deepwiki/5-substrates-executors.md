<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/harness2 · page 5 Substrates (Executors) · fetched 2026-11-24 -->

# Substrates (Executors)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/substrate/codex.py](harness2/substrate/codex.py)
- [harness2/substrate/opencode.py](harness2/substrate/opencode.py)

</details>



Substrates provide a unified abstraction layer over underlying agent frameworks and execution engines in `harness2`. They encapsulate how editable harness trees (system prompts, guardrails, memory, tools, and scripts) are materialized, how solver rollouts are executed via benchmark launchers, how execution trajectories are parsed into a shared grammar, and how preflight health checks are enforced before incurring execution costs.

Sources: `harness2/substrate/__init__.py:1-20` [harness2/substrate/__init__.py:1-20](), `harness2/substrate/base.py:1-30` [harness2/substrate/base.py:1-30]()

---

## The Substrate Protocol

The core execution contract is defined by the `Substrate` protocol in `harness2/substrate/base.py`. Concrete substrates implement methods to manage surface schemas, stage file trees, run executions, normalize trajectory logs, and verify system readiness.

```
Diagram: Substrate Interface and Execution Flow
----------------------------------------------
graph TD
    subnames["SubstrateProtocol"] -->|specifies| methods["Methods"]
    methods --> surface["surface() -> SurfaceSpec"]
    methods --> materialise["materialise(tree_dir, spec, ctx) -> Install"]
    methods --> execute["execute(task_ref, install, run_ids, timeout) -> list[Path]"]
    methods --> read_trajectory["read_trajectory(stream_path, ...) -> str"]
    methods --> preflight["preflight() -> None"]
    
    install_struct["Install"] -->|contains| staging_dir["staging_dir: Path"]
    install_struct -->|contains| fingerprint["fingerprint: str"]
    
    req_struct["RunRequest"] -->|contains| task_ref["task_ref: str"]
    req_struct -->|contains| run_ids["run_ids: tuple[str, ...]"]
```
Sources: `harness2/substrate/base.py:26-81` [harness2/substrate/base.py:26-81]()

The key classes and types defined in `base.py` include:
- `Install`: Represents a materialized harness ready for execution, tracking a staging directory and source tree fingerprint [harness2/substrate/base.py:26-33] [harness2/substrate/base.py:26-33].
- `RunRequest`: Encapsulates parameters for a single task execution request handled by a benchmark launcher [harness2/substrate/base.py:35-42] [harness2/substrate/base.py:35-42].
- `Launcher`: A callable type definition mapping a `RunRequest` and an `Install` to a list of run directories [harness2/substrate/base.py:44-44] [harness2/substrate/base.py:44-44].
- `Substrate`: The runtime protocol implemented by agent executors [harness2/substrate/base.py:47-81] [harness2/substrate/base.py:47-81].

Sources: `harness2/substrate/base.py:26-81` [harness2/substrate/base.py:26-81]()

---

## Natural Language Space to Code Entity Space

To connect conceptual execution framework names to their concrete code implementations, the following diagram maps natural language roles to symbols defined within `harness2/substrate`.

```
Diagram: Substrate Natural Language to Code Mapping
--------------------------------------------------
graph TD
    sub["AgentFrameworkAbstraction"] -->|implemented by| proto["SubstrateProtocol"]
    proto -->|file definition| base_py["harness2/substrate/base.py"]
    
    opencode_concept["OpenCodeDefaultExecutor"] -->|class entity| opencode_sub["OpencodeSubstrate"]
    opencode_concept -->|surface schema| opencode_surf["OPENCODE_SURFACE"]
    opencode_sub -->|module source| opencode_py["harness2/substrate/opencode.py"]
    
    codex_concept["CodexCLIExecutor"] -->|class entity| codex_sub["CodexSubstrate"]
    codex_concept -->|surface schema| codex_surf["CODEX_SURFACE"]
    codex_sub -->|module source| codex_py["harness2/substrate/codex.py"]
    
    base_py -->|exported via| init_py["harness2/substrate/__init__.py"]
    opencode_py -->|exported via| init_py
    codex_py -->|exported via| init_py
```
Sources: `harness2/substrate/__init__.py:1-40` [harness2/substrate/__init__.py:1-34](), `harness2/substrate/base.py:47-81` [harness2/substrate/base.py:47-81]()

---

## Substrate Implementations

`harness2` ships with two primary substrate executors supporting different agent interaction paradigms and sandboxing models.

### 5.1 OpenCode Substrate
The default execution substrate (`OpencodeSubstrate`) utilizes `OPENCODE_SURFACE` schemas and supports multiple installation modes. It handles session invocation, tool configuration, and harness materialization for benchmark environments.
- For details, see [OpenCode Substrate](#5.1).

Sources: `harness2/substrate/opencode.py:15-173` [harness2/substrate/opencode.py:15-173]()

### 5.2 Codex Substrate
The Codex CLI executor (`CodexSubstrate`) utilizes `CODEX_SURFACE` schemas and provides specific sandboxing configurations when invoked via the `--substrate cx` flag.
- For details, see [Codex Substrate](#5.2).

Sources: `harness2/substrate/codex.py:15-180` [harness2/substrate/codex.py:15-180]()

---

