<!-- source: DeepWiki mcp.deepwiki.com · repo deeplethe/sandstorm · page 7 Recipes & Integrations · fetched 2026-11-16 -->

# Recipes & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/INTEGRATION-CUBESANDBOX.md](docs/INTEGRATION-CUBESANDBOX.md)
- [recipes/README.md](recipes/README.md)
- [recipes/cube-langgraph/README.md](recipes/cube-langgraph/README.md)
- [recipes/jupyter-kernel/README.md](recipes/jupyter-kernel/README.md)
- [recipes/jupyter-kernel/build.sh](recipes/jupyter-kernel/build.sh)
- [recipes/langgraph-react/DEMO.md](recipes/langgraph-react/DEMO.md)
- [recipes/postgres-fixture/README.md](recipes/postgres-fixture/README.md)
- [recipes/postgres-fixture/build.sh](recipes/postgres-fixture/build.sh)
- [recipes/postgres-fixture/demo.py](recipes/postgres-fixture/demo.py)

</details>



## Purpose & Scope

The `recipes/` directory provides prebaked rootfs image definitions, initialization scripts, and framework integrations designed to demonstrate sandstorm's core fork-on-write capability (`[recipes/README.md:1-7]`). While the primary marketing framing targets AI agents requiring millisecond-scale parallel branching, the underlying primitive provides hardware-isolated `KVM` microVM child clones from a warmed parent for any workload (`[recipes/README.md:3-6]`). 

This parent page provides a high-level overview of the recipe catalog, third-party integrations (such as Tencent Cloud's CubeSandbox), and agent framework harnesses. For detailed implementation mechanics, see [Base Image Recipes](#7.1) and [Agent Branching Demos](#7.2).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["PythonNumPyRecipe"]
      B["PostgresFixtureRecipe"]
      C["JupyterKernelRecipe"]
      D["CubeSandboxIntegration"]
    end
    subgraph "CodeEntitySpace"
      E["recipes/python-numpy/build.sh"]
      F["recipes/postgres-fixture/build.sh"]
      G["recipes/jupyter-kernel/build.sh"]
      H["docs/INTEGRATION-CUBESANDBOX.md"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: `[recipes/README.md:1-20]`, `[docs/INTEGRATION-CUBESANDBOX.md:1-21]`, `[recipes/postgres-fixture/build.sh:1-38]`

---

## Catalog of Prebaked Base Images

Sandstorm recipes transform public OCI/Docker images into warmed parent rootfs snapshots (`[recipes/README.md:35-38]`). By performing expensive initialization steps—such as Python package imports, database `initdb`, or toolchain compilation—once during parent build time, subsequent child forks inherit the exact post-warmup memory and disk state via `mmap` copy-on-write (`[recipes/README.md:59-71]`).

| Problem Solved | Recipe Directory | Base Image / Toolchain | Performance Advantage |
|---|---|---|---|
| **Database Test Fixtures** | `recipes/postgres-fixture/` | `postgres:16` | `initdb` runs once at parent build; child fork gets ready-to-query DB in ~10 ms (`[recipes/README.md:16-16]`, `[recipes/postgres-fixture/README.md:27-28]`). |
| **Code-Interpreter Agents** | `recipes/jupyter-kernel/` | `quay.io/jupyter/scipy-notebook` | Full SciPy stack pre-imported; ~1 ms per fresh kernel session (`[recipes/README.md:18-18]`, `[recipes/jupyter-kernel/README.md:10-16]`). |
| **Browser Automation Farms** | `recipes/playwright-browser/` | `mcr.microsoft.com/playwright` | Warmed headless Chromium at ~10 ms instead of ~2 s cold boot (`[recipes/README.md:17-17]`). |
| **General Compute Fan-Out** | `recipes/python-numpy/` | `python:3.12-slim` | Canonical benchmark rootfs measuring pause windows and multi-branch memory scaling (`[recipes/README.md:19-19]`). |

For deep-dive instructions on `build.sh` patterns, bundle structures, and execution harnesses, see [Base Image Recipes](#7.1).

Sources: `[recipes/README.md:10-72]`, `[recipes/postgres-fixture/README.md:1-58]`, `[recipes/jupyter-kernel/README.md:1-33]`

---

## Agent Branching & Parallelism Demos

Stateful AI agents often need to explore multiple reasoning paths concurrently from the exact same in-flight conversational and memory state (`[recipes/README.md:14-14]`). Sandstorm provides host-side orchestration scripts that capture a running agent, fork multiple grandchildren via `POST /v1/sandboxes/:id/branch`, and inject distinct prompt hints via side-channel files (`[recipes/langgraph-react/DEMO.md:11-32]`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["LangGraphReActDemo"]
      B["CrewAIFanout"]
      C["SpeculativeAgent"]
    end
    subgraph "CodeEntitySpace"
      D["recipes/langgraph-react/demo.sh"]
      E["recipes/crewai-fanout/"]
      F["recipes/speculative-agent/"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: `[recipes/README.md:14-14]`, `[recipes/langgraph-react/DEMO.md:91-99]`

The integration harnesses cover major multi-agent and workflow frameworks, including LangGraph ReAct, CrewAI, AutoGen, OpenAI Swarm, and Model Context Protocol (MCP) clients (`[recipes/README.md:27-34]`). For step-by-step benchmark methodologies, log outputs, and divergence metrics, see [Agent Branching Demos](#7.2).

Sources: `[recipes/README.md:14-34]`, `[recipes/langgraph-react/DEMO.md:1-66]`

---

## Third-Party Integrations: CubeSandbox

Sandstorm can operate alongside full cluster runtimes like Tencent Cloud's CubeSandbox (`[docs/INTEGRATION-CUBESANDBOX.md:1-11]`). While CubeSandbox provides multi-node cluster scheduling and an E2B-compatible REST API (`[docs/INTEGRATION-CUBESANDBOX.md:11-19]`), Sandstorm provides a specialized fork-on-write primitive (`[docs/INTEGRATION-CUBESANDBOX.md:11-17]`).

| Component | Sandstorm (`sandstormd`) | CubeSandbox (`CubeMaster` / `Cubelet`) |
|---|---|---|
| **Hypervisor / VMM** | Firecracker (`[docs/INTEGRATION-CUBESANDBOX.md:12-13]`) | Custom rust-vmm VMM (`[docs/INTEGRATION-CUBESANDBOX.md:12-13]`) |
| **Fork-on-Write** | Shipped (`POST /v1/sandboxes/:id/branch`) (`[docs/INTEGRATION-CUBESANDBOX.md:14-17]`) | Roadmap item ("Event-level snapshot rollback") (`[docs/INTEGRATION-CUBESANDBOX.md:17-17]`) |
| **Clustering** | Single-node daemon fleet primitive (`[docs/INTEGRATION-CUBESANDBOX.md:18-18]`) | Multi-node cluster with master/node architecture (`[docs/INTEGRATION-CUBESANDBOX.md:18-18]`) |

Engineers deploying both systems can route steady-state, E2B-compatible agent tasks to CubeSandbox while utilizing Sandstorm for high-frequency fork-and-explore workloads (`[recipes/cube-langgraph/README.md:46-86]`).

Sources: `[docs/INTEGRATION-CUBESANDBOX.md:1-100]`, `[recipes/cube-langgraph/README.md:1-147]`

---

