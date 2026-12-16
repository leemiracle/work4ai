<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 13 pydantic-ai-harness Capability Library · fetched 2026-11-13 -->

# pydantic-ai-harness Capability Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/capabilities/overview.md](docs/capabilities/overview.md)
- [docs/comparisons/index.md](docs/comparisons/index.md)
- [docs/comparisons/vs-openhands.md](docs/comparisons/vs-openhands.md)
- [docs/comparisons/vs-strands.md](docs/comparisons/vs-strands.md)
- [docs/harness/index.md](docs/harness/index.md)
- [docs/navigation.yml](docs/navigation.yml)
- [src/pydantic_ai_harness/README.md](src/pydantic_ai_harness/README.md)
- [src/pydantic_ai_harness/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md](src/pydantic_ai_harness/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md)
- [src/pydantic_ai_harness/pydantic_ai_harness/__init__.py](src/pydantic_ai_harness/pydantic_ai_harness/__init__.py)
- [src/pydantic_ai_harness/pyproject.toml](src/pydantic_ai_harness/pyproject.toml)
- [tests/harness/test_capability_combine.py](tests/harness/test_capability_combine.py)
- [tests/harness/test_docs_parity.py](tests/harness/test_docs_parity.py)

</details>



## Purpose and Scope

The **pydantic-ai-harness** package is the official capability library and harness for Pydantic AI [src/pydantic_ai_harness/README.md:1-15] [docs/harness/index.md:1-14]. It provides 50+ composable capabilities and ready-to-use harnesses such as `Coder` and `Researcher` that extend the core Pydantic AI agent runtime [src/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md:1-19]. 

While the core `pydantic-ai` package supplies the fundamental agent loop, model integrations, tool execution semantics, and lightweight capability abstractions [docs/capabilities/overview.md:1-24], **pydantic-ai-harness** delivers production-grade solutions for:
- Workspace and sandbox management (local and cloud-isolated file/shell environments) [src/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md:1-3]
- Context management and history compaction strategies [src/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md:1-3]
- Sub-agent delegation, planning, and knowledge retrieval [src/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md:1-3]
- Durable execution integration and step persistence stores [src/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md:1-3]
- Hosted SaaS integrations, browsing, and advanced web search [src/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md:1-3]
- Safety guardrails, prompt injection defenses, and spend limits [src/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md:1-3]

This page serves as a high-level overview. For deep technical details, configuration parameters, and code implementations, follow the links to the child sections below.

Sources: `src/pydantic_ai_harness/README.md:1-15`, `docs/harness/index.md:1-14`, `src/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md:1-19`

---

## The pydantic-ai-harness Package Layout and Composition Model

The harness is built around Pydantic AI's `AbstractCapability` primitive [tests/harness/test_capability_combine.py:46-54]. Each capability encapsulates related tools, static or dynamic instructions, model settings, and lifecycle hooks [docs/capabilities/overview.md:9-16]. 

Key organizational patterns include:
- **Modularity:** Capabilities can be mixed and matched via `Agent(capabilities=[...])` [src/pydantic_ai_harness/.agents/skills/pydantic-ai-harness/SKILL.md:1-17]. Complete harnesses like `Coder` are combined capabilities that decompose into simpler building blocks [src/pydantic_ai_harness/README.md:15-16].
- **Optional Dependencies & Extras:** The package defines fine-grained optional dependency groups in `pyproject.toml` (e.g., `coder`, `researcher`, `modal`, `e2b`, `temporal`, `aws-lambda`) so that environments only install required SDKs [src/pydantic_ai_harness/pyproject.toml:48-105].
- **Lazy Exports:** Public classes are lazily imported and exposed through `src/pydantic_ai_harness/pydantic_ai_harness/__init__.py` to minimize import overhead [src/pydantic_ai_harness/pydantic_ai_harness/__init__.py:1-182].

Sources: `src/pydantic_ai_harness/pyproject.toml:48-105`, `src/pydantic_ai_harness/pydantic_ai_harness/__init__.py:1-182`, `tests/harness/test_capability_combine.py:46-54`

---

## Notable Harness Capabilities and Harnesses

The library covers a vast array of functional domains:
- **Complete Harnesses:** `Coder` (autonomous coding stack with files, shell, repo context, planning, and sub-agents) and `Researcher` (web research and fetching) [docs/capabilities/overview.md:25-33].
- **Workspaces & Sandboxes:** `FileSystem`, `Shell`, `LocalWorkspace`, `ModalSandbox`, `E2BSandbox`, `SpritesSandbox`, `DaytonaSandbox`, `BoxdSandbox`, `SmolSandbox`, `BoxLiteSandbox`, `DockerSandbox`, `SSHWorkspace`, and `BubblewrapSandbox` [docs/capabilities/overview.md:38-54].
- **Compaction & Context:** `SummarizingCompaction`, `SlidingWindowCompaction`, `TieredCompaction`, `FallbackCompaction`, `ClearToolResults`, `ReportContextUsage`, and `ToolOutputLimits` [src/pydantic_ai_harness/pydantic_ai_harness/__init__.py:21-33].
- **Delegation & Knowledge:** `SubAgents`, `Planning`, `Advisor`, `DynamicWorkflow`, `BackgroundTools`, `Skills`, `Memory`, `ConversationSearch`, and `AskUser` [src/pydantic_ai_harness/pydantic_ai_harness/__init__.py:8-86].
- **Durability & Persistence:** `StepPersistence`, `AbsurdDurability`, `PGTaskDurability`, and `AzureDurableTaskDurability` [src/pydantic_ai_harness/pydantic_ai_harness/__init__.py:8-86].
- **SaaS & Search Integrations:** `StackOne`, `Grain`, `PostHog`, `ExaSearch`, `YouSearch`, and `BrowserUse` [src/pydantic_ai_harness/pydantic_ai_harness/__init__.py:8-86].
- **Safety & Guardrails:** `Guardrails`, `PromptInjectionDefender`, `ToolCallJudge`, `ApprovalReviewer`, and `SpendLimits` [src/pydantic_ai_harness/pydantic_ai_harness/__init__.py:8-86].

Sources: `docs/capabilities/overview.md:25-54`, `src/pydantic_ai_harness/pydantic_ai_harness/__init__.py:8-86`

---

## Capability Combination Policies

To prevent conflicts or undefined behavior when multiple capabilities are attached, every harness capability declares a strict combination policy verified by `tests/harness/test_capability_combine.py` [tests/harness/test_capability_combine.py:1-161]:
- **Combines:** Multiple instances merge field-by-field if they share an identifying configuration (e.g., limits or memory stores) [tests/harness/test_capability_combine.py:138-144].
- **Anonymous:** Multiple distinct instances can coexist independently (e.g., multiple sub-agents) [tests/harness/test_capability_combine.py:96-100].
- **Collides:** Capabilities registering conflicting fixed tool names cannot coexist without explicit scoping [tests/harness/test_capability_combine.py:116-128].
- **Rejected:** Singleton capabilities enforced per agent run raise a `UserError` if duplicated [tests/harness/test_capability_combine.py:103-112].

Sources: `tests/harness/test_capability_combine.py:1-161`

---

## Documentation Parity and Quality Enforcement

The package maintains rigorous parity between implementation and documentation [tests/harness/test_docs_parity.py:1-12]:
- Every capability submodule must include a dedicated `README.md` [tests/harness/test_docs_parity.py:69-74].
- All capabilities must be linked from the top-level README [tests/harness/test_docs_parity.py:78-88].
- Automated unit tests in `tests/harness/test_docs_parity.py` validate schema compliance, doc presence, and naming conventions in CI [tests/harness/test_docs_parity.py:62-88].

Sources: `tests/harness/test_docs_parity.py:1-88`

---

## Relationship Diagrams

### Diagram: Natural Language Space to Code Entity Space
```mermaid
graph LR
  NL["Natural Language Space"] --> CodeSpace["Code Entity Space"]

  subgraph Natural Language Space
    NL1["\"'Coder' coding agent\""]
    NL2["\"'Researcher' web research agent\""]
    NL3["\"'LocalWorkspace' and 'ModalSandbox' environments\""]
    NL4["\"'SummarizingCompaction' context management\""]
    NL5["\"'SpendLimits' and 'Guardrails' safety controls\""]
  end

  subgraph Code Entity Space
    C1["pydantic_ai_harness.coder.Coder"]
    C2["pydantic_ai_harness.researcher.Researcher"]
    C3["pydantic_ai_harness.filesystem.FileSystem"]
    C4["pydantic_ai_harness.modal_sandbox.ModalSandbox"]
    C5["pydantic_ai_harness.compaction.SummarizingCompaction"]
    C6["pydantic_ai_harness.spend.SpendLimits"]
  end

  NL1 --> C1
  NL2 --> C2
  NL3 --> C3
  NL3 --> C4
  NL4 --> C5
  NL5 --> C6
```
Sources: `src/pydantic_ai_harness/README.md:1-111`, `src/pydantic_ai_harness/pydantic_ai_harness/__init__.py:1-182`

### Diagram: Pydantic AI Core vs Harness Integration
```mermaid
graph TD
  Core["pydantic-ai Core Package"] --> Agent["pydantic_ai.agent.Agent"]
  Harness["pydantic-ai-harness Package"] --> Capabilities["pydantic_ai_harness AbstractCapability"]

  Agent -->|Invokes| Toolsets["AbstractToolset"]
  Agent -->|Executes| Lifecycle["Lifecycle Hooks"]
  
  Capabilities -->|Registers| Tools["File & Shell Tools"]
  Capabilities -->|Intercepts| Lifecycle
  Harness -->|Composes into| Agent
```
Sources: `docs/capabilities/overview.md:1-24`, `src/pydantic_ai_harness/pydantic_ai_harness/__init__.py:1-182`

---

## Linking to Detailed Child Pages

For comprehensive technical documentation, architecture specs, and configuration examples, refer to the following child pages:

| Section | Title | Description |
|---------|-------|-------------|
| 13.1 | [Workspaces, Filesystem, Shell, and Coder](#13.1) | FileSystem/Shell toolsets, workspace backends (Local, Modal, E2B, Sprites, Smol, SSH, Bubblewrap), and Coder harness setup. |
| 13.2 | [Context Management and Compaction](#13.2) | Compaction strategies (summarizing, sliding window, tiered, fallback), clearing tool results, and usage/output limits. |
| 13.3 | [Code Mode](#13.3) | Routing tool calls through a single Python script in the Monty sandbox with eager, streaming, and speculative execution. |
| 13.4 | [Delegation, Planning, and Knowledge](#13.4) | SubAgents, Planning, Advisor, DynamicWorkflow, BackgroundTools, Skills, Memory, ConversationSearch, and AskUser. |
| 13.5 | [Safety, Spend Limits, and Guardrails](#13.5) | Guardrails, PromptInjectionDefender, ToolCallJudge, ApprovalReviewer, and SpendLimits with budget stores. |
| 13.6 | [Step Persistence and Durability Backends](#13.6) | StepPersistence stores (file, SQLite, Postgres, MongoDB) and durability capabilities (AWS Lambda, Absurd, PGTask, Render). |
| 13.7 | [Research, Browsing, and SaaS Integrations](#13.7) | Researcher, Exa/You.com search, browser tooling, and SaaS integrations (Slack, Linear, Notion, GitHub, StackOne, Grain, PostHog, Logfire MCP). |
| 13.8 | [ACP and gh-aw Integrations](#13.8) | Experimental Agent Client Protocol adapter/server and GitHub Agentic Workflows (gh-aw) engine definitions. |
| 13.9 | [Authoring and Testing Capabilities](#13.9) | Capability authoring guidelines, core-boundary rules, concurrency, docs parity requirements, and test patterns. |

Sources: `docs/harness/index.md:1-107`, `src/pydantic_ai_harness/README.md:1-111`

---

