<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/envharness · page 4 Environment Bridges · fetched 2026-11-24 -->

# Environment Bridges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envharness/bridges/__init__.py](envharness/bridges/__init__.py)

</details>



The bridge layer is responsible for adapting diverse, frozen benchmarks into the unified `ActionableEnv` interface. By implementing this interface, each benchmark becomes compatible with the EnvHarness mutation loop, allowing the **HarnessAgent** to inject **Rules**, **Setup**, and **Link** components without modifying the underlying benchmark's source code [README.md:16-21]().

## The Bridge Interface

Every bridge must implement the `ActionableEnv` abstract base class. This ensures that the orchestrator and the policy agent can interact with any environment—whether it is a text-based household sim or a Dockerized software repository—using the same set of primitives: `reset`, `step`, and `observe` [README.md:61-66]().

### Conceptual Architecture: Natural Language to Code Entity Space

The following diagram illustrates how natural language task descriptions and agent actions are translated into code entities within the bridge layer.

**Bridge Translation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskDesc["'Fix the bug in the logger'"]
        AgentAction["'Run ls -R'"]
    end

    subgraph "Code Entity Space (Bridge Layer)"
        direction TB
        AE["ActionableEnv (ABC)"]
        Registry["registry.py: register_env()"]
        
        subgraph "Concrete Implementations"
            Toy24["Toy24Env"]
            Alf["AlfworldEnv"]
            SWE["SwebenchEnv"]
            WA["WebArenaEnv"]
        end

        ToolReg["ToolRegistry"]
        Obs["Observation (Pydantic)"]
    end

    TaskDesc -->|Parsed by| AE
    AgentAction -->|Validated by| ToolReg
    Toy24 -.->|implements| AE
    Alf -.->|implements| AE
    SWE -.->|implements| AE
    WA -.->|implements| AE
    AE -->|Returns| Obs
```
**Sources:** [README.md:61-66](), [envharness/bridges/__init__.py:1-28]()

---

## Supported Bridges

EnvHarness currently supports five primary bridges, ranging from simple logic puzzles to complex web navigation and software engineering tasks.

### Toy24 Bridge
The **Toy24** bridge is a dependency-free implementation of the "24" puzzle (using four numbers and basic arithmetic to reach the total of 24). It serves as the primary template for developers looking to add new environments because it requires no external infrastructure like Docker or Playwright.

For details on implementation and the solver, see **[Toy24 Bridge](#4.1)**.

### ALFWorld Bridge
The **ALFWorld** bridge adapts the text-based household simulator. It handles the translation of high-level text commands into environment actions and manages complex state tracking. Key features include a repetition guard to prevent agent loops and specialized observation styling.

For details on state management and task pinning, see **[ALFWorld Bridge](#4.2)**.

### SWE-bench Bridge
The **SWE-bench** bridge facilitates software engineering tasks by wrapping Docker containers. Each task corresponds to a real GitHub issue. The bridge manages the Docker lifecycle, provides a bash tool interface for the agent, and integrates with the official SWE-bench evaluation scripts.

For details on Docker isolation and the bash tool, see **[SWE-bench Bridge](#4.3)**.

### WebArena Bridge
The **WebArena** bridge enables web navigation tasks using `browsergym` and Playwright. It supports multi-site environments hosted in Docker. A unique feature of this bridge is its support for the `WEBARENA_RB` action format, which allows for delegation to specialized reasoning agents.

For details on browser automation and site stacks, see **[WebArena Bridge](#4.4)**.

### OfficeQA and SpreadsheetBench Bridges
These bridges focus on document manipulation. **OfficeQA** involves question answering over office documents, while **SpreadsheetBench** requires the agent to manipulate spreadsheets via Python code, which is then graded by a LibreOffice-based Online Judge.

For details on document processing and the Online Judge integration, see **[OfficeQA and SpreadsheetBench Bridges](#4.5)**.

---

## Bridge Composition Logic

Because an `EnvHarness` wrapper is itself an `ActionableEnv`, bridges can be stacked. The diagram below shows how a concrete bridge (e.g., `SwebenchEnv`) is encapsulated by the harness layers.

**Harness Stacking over Bridges**
```mermaid
graph LR
    subgraph "Harness Stack"
        Link["LinkHarness"]
        Rules["RulesHarness"]
        Setup["SetupHarness"]
    end

    subgraph "Bridge Layer"
        Bridge["ActionableEnv Implementation<br/>(e.g., AlfworldEnv)"]
    end

    subgraph "External World"
        Benchmark["Frozen Benchmark Code"]
    end

    Link --> Rules
    Rules --> Setup
    Setup --> Bridge
    Bridge --> Benchmark
```
**Sources:** [README.md:23-31](), [README.md:61-63]()

---

