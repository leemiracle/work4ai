<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/BlenderWorld · page 4 Harbor Integration · fetched 2026-11-18 -->

# Harbor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blenderworld/harbor_export.py](blenderworld/harbor_export.py)
- [docs/harbor.md](docs/harbor.md)

</details>



## Purpose and Scope

BlenderWorld provides native integration with the Harbor evaluation framework, enabling the 223 benchmark tasks to be exported as self-contained, reproducible task packages [docs/harbor.md:1-6](). This page provides a high-level overview of the Harbor integration layer, covering task generation, container configuration, and the Model Context Protocol (MCP) bridge used during agent execution.

For detailed technical breakdowns of each sub-topic, refer to the respective child pages:
- [Harbor Export](#4.1) for the `export_harbor` pipeline and task asset generation [blenderworld/harbor_export.py:135-136]().
- [Harbor Container Assets](#4.2) for Dockerfiles, runtime environment setups, and test scripts [docs/harbor.md:47-54]().
- [Blender MCP Bridge](#4.3) for the `mcp_bridge.py` stdio server and `blender_startup.py` integration [blenderworld/harbor_export.py:89-94]().

Sources: `blenderworld/harbor_export.py:135-136`, `docs/harbor.md:1-6`, `docs/harbor.md:47-54`, `blenderworld/harbor_export.py:89-94`

---

### Diagram: Harbor Task Export Pipeline

```mermaid
graph TD
    A["FrozenDataset"] -->| "bw export-harbor" | B[export_harbor]
    B --> C[_harbor]
    B --> D[_copy_dataset_task]
    D --> E[task.json]
    D --> F[rubrics.json]
    B --> G[_config]
    G --> H[task.toml]
    B --> I[_instruction]
    I --> J[instruction.md]
    
    sub: "Code Entity Space"
    click B "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
    click C "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
    click D "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
    click G "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
    click I "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
```
*Figure 4.1: Mapping natural language export requests to concrete functions in `blenderworld/harbor_export.py`.*

Sources: `blenderworld/harbor_export.py:1-160`, `docs/harbor.md:1-44`

---

## 4.1 Harbor Export

The export pipeline translates frozen dataset entries into Harbor-compatible task directories [docs/harbor.md:3-5](). Handled primarily by `export_harbor()` in `blenderworld/harbor_export.py` [blenderworld/harbor_export.py:135-136](), this process validates the dataset, generates `task.toml` configuration files via `_config()` [blenderworld/harbor_export.py:55-114](), creates contextual instructions via `_instruction()` [blenderworld/harbor_export.py:32-53](), and packages required inputs.

For detailed information on manifest generation, task hashing, and structural scaffolding, see [Harbor Export](#4.1).

Sources: `blenderworld/harbor_export.py:32-136`, `docs/harbor.md:3-44`

---

## 4.2 Harbor Container Assets

Harbor task execution relies on distinct agent and verifier container boundaries [docs/harbor.md:36-37](). The agent environment provisions Blender, Node.js, and coding agents (`codex` or `claude-code`) [docs/harbor.md:48-49](), while the verifier environment hosts the isolated evaluation harness and vision/agent judges [docs/harbor.md:52-54](). Credential routing and environment templates are managed through files such as `verifier.env.example` [docs/harbor.md:32,52-54]().

For detailed information on Dockerfiles, resource limits, and execution scripts, see [Harbor Container Assets](#4.2).

Sources: `docs/harbor.md:32-68`

---

## 4.3 Blender MCP Bridge

To assist coding agents during 3D scene generation, BlenderWorld integrates a Model Context Protocol (MCP) server [blenderworld/harbor_export.py:89-94](). Launched via `bw-blender-mcp` [blenderworld/harbor_export.py:92](), the stdio transport server communicates with the agent to expose scene inspection tools, viewport rendering triggers, and direct `bpy` execution capabilities [docs/harbor.md:49,64]().

For detailed information on the `mcp_bridge.py` server architecture and `blender_startup.py` tools, see [Blender MCP Bridge](#4.3).

Sources: `blenderworld/harbor_export.py:89-94`, `docs/harbor.md:49,64`

---

### Diagram: Execution and Verification Flow

```mermaid
graph TD
    A["HarborRunner"] -->| "harbor run" | B[AgentContainer]
    B -->| "stdio mcp" | C[bw-blender-mcp]
    C -->| "bpy execution" | D[BlenderRuntime]
    B -->| "exports final.blend" | E[VerifierContainer]
    E --> F[EvaluatorLifecycle]
    F --> G[RewardCalculation]
    
    sub: "Code Entity Space"
    click C "https://github.com/QwenLM/BlenderWorld/blob/main/blenderworld/harbor_export.py"
```
*Figure 4.2: Runtime control flow linking agent containers to the Blender MCP bridge and verifier pipeline.*

Sources: `blenderworld/harbor_export.py:89-94`, `docs/harbor.md:56-68`

---

