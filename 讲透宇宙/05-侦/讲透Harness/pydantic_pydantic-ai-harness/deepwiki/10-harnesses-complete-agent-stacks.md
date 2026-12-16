<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 10 Harnesses: Complete Agent Stacks · fetched 2026-11-13 -->

# Harnesses: Complete Agent Stacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/capability-creation.md](docs/capability-creation.md)
- [docs/coder.md](docs/coder.md)
- [examples/coding_agent.py](examples/coding_agent.py)
- [pydantic_ai_harness/capability_creation/README.md](pydantic_ai_harness/capability_creation/README.md)
- [pydantic_ai_harness/capability_creation/__init__.py](pydantic_ai_harness/capability_creation/__init__.py)
- [pydantic_ai_harness/capability_creation/_capability.py](pydantic_ai_harness/capability_creation/_capability.py)
- [pydantic_ai_harness/coder/README.md](pydantic_ai_harness/coder/README.md)
- [pydantic_ai_harness/coder/TERMINAL_BENCH.md](pydantic_ai_harness/coder/TERMINAL_BENCH.md)
- [pydantic_ai_harness/coder/__init__.py](pydantic_ai_harness/coder/__init__.py)
- [pydantic_ai_harness/coder/_agent.py](pydantic_ai_harness/coder/_agent.py)
- [pydantic_ai_harness/coder/_capability.py](pydantic_ai_harness/coder/_capability.py)
- [pydantic_ai_harness/coder/_instructions.py](pydantic_ai_harness/coder/_instructions.py)

</details>



This page provides a high-level overview of the pre-composed agent stacks, known as "harnesses," that are shipped as capabilities within the `pydantic-ai-harness` library. These harnesses offer complete, ready-to-use agents for common tasks like coding and research. Additionally, this page introduces the concept of self-extension through Capability Creation, allowing agents to dynamically author and persist new capabilities at runtime.

## Coder Harness

The `Coder` harness is a pre-composed capability designed for autonomous software engineering tasks. It provides an agent with a comprehensive set of tools and guidance to investigate, edit, and test local codebases. The `Coder` capability combines several underlying capabilities to offer a robust coding environment.

The `Coder` harness includes six core tools: `read_file`, `write_file`, `edit_file`, `list_files`, `grep`, and `shell`. These tools enable the agent to interact with the filesystem, perform searches, and execute arbitrary shell commands. The `shell` tool supports both foreground and background execution, allowing for long-running processes that can outlive individual agent runs. For details on these tools and their behavior, see [Coder Harness](#10.1).

Beyond its toolset, `Coder` integrates context management and instruction sets. It includes default instructions emphasizing best practices in software development, such as focused edits, testing, and pragmatic simplicity [pydantic_ai_harness/coder/_instructions.py:3-42](). The harness also incorporates `RepoContext` for understanding repository structure, and compaction capabilities like `ClearToolResults` and `WarnNearLimits` to manage the agent's context window effectively [pydantic_ai_harness/coder/_capability.py:73-75](). A private `_RepairToolArguments` capability is included to fix malformed JSON arguments before tool validation [pydantic_ai_harness/coder/_capability.py:21-41]().

The `Coder` harness can be instantiated directly or used via the exported `pydantic_ai_harness.coder:coder_agent` for CLI usage [pydantic_ai_harness/coder/_agent.py:7-10](). Benchmarking results for `Coder` on Terminal-Bench 2.1 are available, providing insights into its performance [pydantic_ai_harness/coder/README.md:8-11]().

**Coder Harness Composition**
```mermaid
graph TD
    subgraph "Coder Harness (pydantic_ai_harness.coder.Coder)"
        A["_RepairToolArguments (JSON Repair)"] --> B["Capability (Instructions + CoderToolset)"]
        B --> C["RepoContext"]
        C --> D["ClearToolResults"]
        D --> E["WarnNearLimits"]
        E --> F["_BoundToolOutputs (ToolOutputLimits)"]
    end
    subgraph "CoderToolset (pydantic_ai_harness.coder._toolset.CoderToolset)"
        T1["read_file"]
        T2["write_file"]
        T3["edit_file"]
        T4["list_files"]
        T5["grep"]
        T6["shell"]
    end
    B -- "Uses" --> T1
    B -- "Uses" --> T2
    B -- "Uses" --> T3
    B -- "Uses" --> T4
    B -- "Uses" --> T5
    B -- "Uses" --> T6
```
Sources: [pydantic_ai_harness/coder/_capability.py:52-77](), [pydantic_ai_harness/coder/_instructions.py:3-42](), [pydantic_ai_harness/coder/README.md:59-68]()

**Coder Agent Example**
```mermaid
graph TD
    subgraph "Python Code"
        P1["from pydantic_ai import Agent"]
        P2["from pydantic_ai_harness.coder import Coder"]
        P3["agent = Agent('anthropic:claude-fable-5', name='coder', capabilities=[Coder('.')])"]
        P4["result = agent.run_sync('Investigate the failing parser test, fix the cause, and run focused checks.')"]
    end
    subgraph "CLI Usage"
        C1["uvx --with 'pydantic-ai-harness[coder]' clai -a pydantic_ai_harness.coder:coder_agent -m anthropic:claude-fable-5"]
    end
    P1 --> P3
    P2 --> P3
    P3 --> P4
```
Sources: [pydantic_ai_harness/coder/README.md:36-57](), [examples/coding_agent.py:1-16]()

Sources: [pydantic_ai_harness/coder/README.md:3-125](), [docs/coder.md:7-121](), [pydantic_ai_harness/coder/TERMINAL_BENCH.md:1-154](), [pydantic_ai_harness/coder/_agent.py:1-11](), [pydantic_ai_harness/coder/_instructions.py:1-42](), [pydantic_ai_harness/coder/__init__.py:1-18](), [examples/coding_agent.py:1-25](), [pydantic_ai_harness/coder/_capability.py:1-77]()

## Capability Creation and Authoring Guide

The `CapabilityCreation` capability empowers agents to extend their own functionality at runtime. This capability exposes tools that allow an agent to write, validate, and persist new `AbstractCapability` subclasses as Python source code to disk [pydantic_ai_harness/capability_creation/_capability.py:30-34](). These authored capabilities can then be activated in subsequent agent runs. For a detailed guide on authoring capabilities, see [Capability Creation and Authoring Guide](#10.2).

`CapabilityCreation` provides three key tools:
- `author_capability(name, code)`: Writes Python code to a specified directory, imports it, and validates it as a `pydantic_ai.capabilities.AbstractCapability` subclass [pydantic_ai_harness/capability_creation/README.md:24-29]().
- `list_authored_capabilities()`: Lists all authored capabilities, including their status and any validation errors [pydantic_ai_harness/capability_creation/README.md:30-31]().
- `disable_authored_capability(name)`: Prevents a specific capability from being injected into future runs [pydantic_ai_harness/capability_creation/README.md:32-33]().

A crucial aspect of `CapabilityCreation` is its activation boundary: authored capabilities become active on the *next* `agent.run(...)`, not the current one [pydantic_ai_harness/capability_creation/README.md:52-57](). This is because the agent's capability set is resolved once at the start of each run. The `CapabilityStore` manages the persistence of these capabilities to disk, ensuring they are available across process restarts [pydantic_ai_harness/capability_creation/_capability.py:71-73]().

**Capability Creation Workflow**
```mermaid
graph TD
    A[Agent identifies need for new behavior] --> B{Call author_capability(name, code)}
    B --> C[Code written to <directory>/<name>.py]
    C --> D[Capability validated (static getters exercised)]
    D -- "Validation Success" --> E[Manifest.json updated (active)]
    D -- "Validation Failure" --> F[Manifest.json updated (error)]
    E --> G[Next agent.run(...) loads active capabilities]
    F --> G
    G --> H[New capability is active in next run]
    H -- "Agent can now use new tools/hooks" --> I[Agent continues task]
```
Sources: [pydantic_ai_harness/capability_creation/README.md:24-33](), [pydantic_ai_harness/capability_creation/README.md:52-57](), [pydantic_ai_harness/capability_creation/_capability.py:30-34]()

Sources: [docs/capability-creation.md:1-98](), [pydantic_ai_harness/capability_creation/_capability.py:1-87](), [pydantic_ai_harness/capability_creation/README.md:1-117](), [pydantic_ai_harness/capability_creation/__init__.py:1-20]()

---

