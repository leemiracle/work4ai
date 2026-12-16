<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/pushing-commits-to-the-repo/SKILL.md](.agents/skills/pushing-commits-to-the-repo/SKILL.md)
- [.github/workflows/compat-test.yml](.github/workflows/compat-test.yml)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [agent_docs/capability-authoring.md](agent_docs/capability-authoring.md)
- [agent_docs/concurrency.md](agent_docs/concurrency.md)
- [agent_docs/index.md](agent_docs/index.md)
- [agent_docs/review-checklist.md](agent_docs/review-checklist.md)
- [docs/index.md](docs/index.md)
- [pydantic_ai_harness/__init__.py](pydantic_ai_harness/__init__.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_docs_parity.py](tests/test_docs_parity.py)
- [uv.lock](uv.lock)

</details>



`pydantic-ai-harness` is the official capability and harness library for [Pydantic AI](https://github.com/pydantic/pydantic-ai) [README.md:13-15](). While core Pydantic AI provides the foundational runtime—the typed agent loop, normalized messages, model profile support, and raw tool execution—complex or long-running agent workflows require additional structure [README.md:13-15](), [AGENTS.md:7-10](). This library provides a collection of over 30 reusable capabilities and complete pre-composed harnesses that plug directly into any agent's `capabilities` list [README.md:13-15]().

## Core vs. Harness Boundary

Understanding the division of labor between Pydantic AI core and `pydantic-ai-harness` is essential for architectural consistency:

*   **Pydantic AI Core**: Owns the primitive runtime, agent loop semantics, normalized messages, provider integrations, tool execution semantics, durable execution primitives, and generic capability hooks [AGENTS.md:7-10]().
*   **Pydantic AI Harness**: Owns optional, batteries-included compositions built on those primitives: coding agent toolsets, file system management, guardrails, persistent memory, context management, planning, sub-agents, and domain-specific integrations [AGENTS.md:11-14]().

When designing new features, changes that affect wire behavior, normalized messages, or tool execution semantics belong in core, whereas reusable compositions and agent toolsets belong in harness [AGENTS.md:16-18](), [agent_docs/capability-authoring.md:17-20]().

**Core vs Harness Architecture**
```mermaid
graph TD
    subgraph "Pydantic AI Core"
        A["Agent (pydantic_ai)"]
        B["AbstractCapability (pydantic_ai.capabilities)"]
        C["AbstractToolset (pydantic_ai.toolsets)"]
    end

    subgraph "Pydantic AI Harness"
        D["AbstractCapability Subclasses"]
        E["Harness Packs (Coder, Researcher)"]
        F["Domain Toolsets & Compaction Subsystems"]
    end

    D -- "Extends" --> B
    E -- "Composes" --> D
    F -- "Implements" --> C
    A -- "Executes with" --> D
```
Sources: [README.md:13-15](), [AGENTS.md:7-14](), [agent_docs/capability-authoring.md:6-15]()

## The Capability Primitive and Catalog

The core abstraction of the harness is the `AbstractCapability`, a self-contained unit of agent behavior that bundles tools, hooks, instructions, and model settings [AGENTS.md:19-22](). 

The harness catalog comprises 30+ capabilities grouped by concern:
*   **Harnesses**: Complete pre-composed agent stacks like `Coder` and `Researcher` [README.md:105-113]().
*   **Execution Environments**: Workspace controls including `FileSystem`, `Shell`, and `ModalSandbox` [README.md:116-123]().
*   **Tools & Native Abilities**: Integrations like `StackOne`, `LocalStack`, and `Macroscope` [README.md:114-118]().
*   **Reasoning, Planning & Delegation**: Subsystems like `Planning`, `SubAgents`, `DynamicWorkflow`, and `Advisor` [README.md:144-153]().
*   **Knowledge & Memory**: Persistent storage and lookup via `Memory`, `Skills`, `RepoContext`, and `PydanticAIDocs` [README.md:156-163]().
*   **Control & Safety**: Guards and validators such as `InputGuardrail`, `OutputGuardrail`, `PromptInjectionDefender`, and `SpendLimits` [README.md:166-173]().

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""The Capability Primitive""]
        B[""Complete Agent Stack""]
        C[""Tool Collection""]
        D[""Lifecycle Hook""]
    end

    subgraph "Code Entity Space"
        A1[""AbstractCapability (pydantic_ai.capabilities)""]
        B1[""Coder / Researcher (pydantic_ai_harness)""]
        C1[""AbstractToolset / WrapperToolset""]
        D1[""before_model_request / after_tool_execute""]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
```
Sources: [README.md:13-15](), [AGENTS.md:19-23](), [agent_docs/capability-authoring.md:6-15]()

## Version Policy and Observability

*   **0.x Version Policy**: Public APIs evolve across minor versions. Breaking changes emit `HarnessDeprecationWarning` via `pydantic_ai_harness._warn` to maintain smooth upgrades [agent_docs/capability-authoring.md:103-114]().
*   **Observability**: OpenTelemetry instrumentation is built directly into capabilities. Significant decisions—such as guardrail refusals, budget limits, or compaction triggers—emit spans on `ctx.tracer`, with sensitive message contents guarded behind `trace_include_content` [AGENTS.md:88-100]().

---
Sources: [README.md:1-120](), [AGENTS.md:1-101](), [agent_docs/capability-authoring.md:1-120]()

## Child Sections

For deep dives into specific aspects of the library, refer to the following child pages:

*   **[Getting Started](#1.1)** — Installation instructions using `uv` or `pip`, provider pass-through extras, Python 3.10+ requirement, quick-start `Coder` example, CLI invocation via `clai`, and the `examples/` directory structure.
*   **[Capabilities Architecture](#1.2)** — Detailed breakdown of `AbstractCapability`, lifecycle hooks (`before_model_request`, `wrap_model_request`, `wrap_run`, `after_tool_execute`), toolsets, `WrapperToolset`, per-run cloning via `for_run`, and merge semantics.
*   **[Package Structure and Public API](#1.3)** — Submodule organization (`_capability.py`, `_toolset.py`), lazy export patterns via `__getattr__` in root `__init__.py`, type checking compliance (`py.typed`), and the automated docs-parity contract.

---

