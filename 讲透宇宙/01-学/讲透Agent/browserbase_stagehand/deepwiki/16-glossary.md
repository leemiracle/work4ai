<!-- source: DeepWiki mcp.deepwiki.com · repo browserbase/stagehand · page 16 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/bin/run.js](packages/cli/bin/run.js)
- [packages/cli/skills/browse/SKILL.md](packages/cli/skills/browse/SKILL.md)
- [packages/cli/src/commands/cloud/search.ts](packages/cli/src/commands/cloud/search.ts)
- [packages/cli/src/commands/screenshot.ts](packages/cli/src/commands/screenshot.ts)
- [packages/cli/src/commands/snapshot.ts](packages/cli/src/commands/snapshot.ts)
- [packages/cli/src/lib/driver/commands/snapshot.ts](packages/cli/src/lib/driver/commands/snapshot.ts)
- [packages/cli/src/lib/driver/commands/types.ts](packages/cli/src/lib/driver/commands/types.ts)
- [packages/cli/tests/cli-cloud-contract.test.ts](packages/cli/tests/cli-cloud-contract.test.ts)
- [packages/evals/README.md](packages/evals/README.md)
- [packages/evals/core/targets/browserbase.ts](packages/evals/core/targets/browserbase.ts)
- [packages/evals/framework/providerConcurrency.ts](packages/evals/framework/providerConcurrency.ts)
- [packages/evals/framework/runner.ts](packages/evals/framework/runner.ts)
- [packages/evals/framework/verifierAdapter.ts](packages/evals/framework/verifierAdapter.ts)
- [packages/evals/tests/core/browserbase-target.test.ts](packages/evals/tests/core/browserbase-target.test.ts)
- [packages/evals/tests/framework/providerConcurrency.test.ts](packages/evals/tests/framework/providerConcurrency.test.ts)
- [packages/evals/tests/framework/runnerProgressEvents.test.ts](packages/evals/tests/framework/runnerProgressEvents.test.ts)
- [packages/evals/tests/tui/run.test.ts](packages/evals/tests/tui/run.test.ts)
- [packages/evals/tui/commands/core.ts](packages/evals/tui/commands/core.ts)
- [packages/evals/tui/commands/run.ts](packages/evals/tui/commands/run.ts)
- [packages/protocol/schemas.ts](packages/protocol/schemas.ts)
- [packages/protocol/stagehand.v4.json](packages/protocol/stagehand.v4.json)
- [packages/sdk-go/client_test.go](packages/sdk-go/client_test.go)
- [packages/sdk-go/models_test.go](packages/sdk-go/models_test.go)
- [packages/sdk-python/src/stagehand/_generated/models.py](packages/sdk-python/src/stagehand/_generated/models.py)
- [packages/sdk-python/tests/test_generated_models.py](packages/sdk-python/tests/test_generated_models.py)
- [packages/sdk-ts/tests/packageContract.test.ts](packages/sdk-ts/tests/packageContract.test.ts)
- [packages/sdk-ts/tests/stagehandCreate.test.ts](packages/sdk-ts/tests/stagehandCreate.test.ts)

</details>



This leaf page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Stagehand repository (https://github.com/browserbase/stagehand). It details the internal architecture, protocol-first design, multi-language SDK parity, evaluation systems, and tooling across the monorepo.

---

## Core System Terms

### V4 (Protocol-First Architecture)
The major v4 version of Stagehand, centered around a shared browser protocol defined in JSON schema. This architecture enables multi-language parity (TypeScript, Python, Go) by decoupling SDK client wrappers from the browser runtime engine.

- **Protocol Definition**: Specified in the JSON schema file `[packages/protocol/stagehand.v4.json:1-20]()`. This schema formally describes JSON-RPC methods like `stagehand.act`, `stagehand.observe`, `stagehand.extract`, and others.  
- **Implementation**: SDK libraries act as thin JSON-RPC clients communicating with a browser extension service worker that implements the runtime logic and communicates with the browser via CDP.

**Code pointers:**  
- Protocol schema: `[packages/protocol/stagehand.v4.json:1-20]()`  
- Example usage and SDK layering: `[README.md:53-89]()`  

Sources: `[packages/protocol/stagehand.v4.json:1-20]()`, `[README.md:53-89]()`

---

### Understudy
Understudy is an internal browser abstraction layer that provides a Playwright-like API to Stagehand’s runtime. It communicates directly over Chrome DevTools Protocol (CDP) without relying on Playwright or Puppeteer as dependencies.

- **Responsibilities**: Handling frame navigation, context management, event routing, shadow DOM traversal, and element locator translation.  
- **CDP Integration**: Manages raw CDP sessions for frames and browser targets, enabling fine-grained command execution and state tracking.

**Code pointers:**  
- Generated Pydantic/Wire models and runtime options: `[packages/sdk-python/src/stagehand/_generated/models.py:26-75]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:26-75]()`

---

### CUA (Computer Use Agent)
CUA refers to legacy model modes from v3, predicated on specialized vision-language models that operate as end-to-end computer-use agents. They capture the concept of having an AI model controlling the browser visually and semantically.

- Replaced in v4 by protocol-first, code-centric onboarding with explicit `act()`, `extract()`, and `observe()` calls, and multi-language SDK parity.  

**Code pointers:**  
- Model configuration schemas: `[packages/protocol/schemas.ts:35-46]()`  

Sources: `[packages/protocol/schemas.ts:35-46]()`

---

### CDP (Chrome DevTools Protocol)
Chrome DevTools Protocol is the underlying communication protocol Stagehand uses to control Chromium-based browsers. It enables sending commands, receiving events, and managing browser state.

- **Event subscription**: Extensions subscribe to CDP events via target routing.  
- **Command routing**: CDP connections are managed and multiplexed for multiple targets including OOPIF frames.

**Code pointers:**  
- Protocol configuration and schemas: `[packages/protocol/schemas.ts:1-60]()`  

Sources: `[packages/protocol/schemas.ts:1-60]()`

---

### OOPIF (Out-of-Process IFrame)
OOPIFs are iframes rendered in separate browser processes. This separation isolates frame execution for security and performance.

- Stagehand natively supports interaction with OOPIFs by tracking and routing commands to distinct CDP connections per frame.  
- Traversal through OOPIFs and shadow DOMs is handled by the advanced locator system called `deepLocator`.

**Code pointers:**  
- Protocol definitions for page navigation: `[packages/protocol/stagehand.v4.json:113-138]()`  

Sources: `[packages/protocol/stagehand.v4.json:113-138]()`

---

### Model Gateway
A Browserbase-hosted service that provides unified access to multiple top-tier LLM providers (OpenAI, Anthropic, Google) via a single API key.

- Automatically routes model inference requests, allowing developers to specify model routing preferences for transparent selection and fallback without worrying about provider-specific details.

**Code pointers:**  
- Model definitions in protocol: `[packages/protocol/schemas.ts:7-46]()`  

Sources: `[packages/protocol/schemas.ts:7-46]()`

---

### FrameRegistry
An internal registry maintaining the topology of frames and their relationships, including cross-process frames in OOPIF scenarios.

- Tracks parents, children, and root frame swaps to manage DOM and event routing correctly.  
- Enables correct mapping of frame values to their corresponding communication sessions.

**Code pointers:**  
- Context and page schemas: `[packages/protocol/stagehand.v4.json:113-151]()`  

Sources: `[packages/protocol/stagehand.v4.json:113-151]()`

---

### CdpConnection
The manager for WebSocket connections to Chromium's CDP endpoints. Responsible for command dispatch, event listening, and multiplexing across multiple browser targets.

- Used extensively within the extension runtime and tests to establish reliable browser communication.

**Code pointers:**  
- Protocol configuration: `[packages/protocol/schemas.ts:1-20]()`  

Sources: `[packages/protocol/schemas.ts:1-20]()`

---

### MCP (Model Context Protocol) & stdio-server
MCP is an open protocol allowing LLMs to interact with external tools. Stagehand implements MCP-based integration servers that use:

- **stdio-server transport**: A standard I/O based JSON-RPC server that agents like Claude or Codex use to communicate with Stagehand tooling.  
- These servers expose commands over MCP for agent code-mode tool calling.

**Code pointers:**  
- CLI and CLI skills integration: `[packages/cli/README.md:1-46]()`  

Sources: `[packages/cli/README.md:1-46]()`

---

### Facade Pattern
Used in integration packages to provide a simplified, unified interface exposing Stagehand’s browser automation capabilities to external AI frameworks.

- Wraps low-level SDK calls with a consistent tool contract for agent frameworks.  
- Abstracts complexity of browser session management, protocol calls, and retry/backoff logic.

**Code pointers:**  
- Evaluation framework runner: `[packages/evals/framework/runner.ts:1-64]()`  

Sources: `[packages/evals/framework/runner.ts:1-64]()`

---

## Automation Primitives & SDK Concepts

### act()
The primary semantic action primitive where instructions — either natural-language or structured `Action` objects — execute browser interactions like clicking or navigation.

- Employs self-healing to adapt to UI changes without failing scripts.  
- Supports options such as explicit locators, variables, timeouts, and cache overrides.

**Code pointers:**  
- Act options and result definitions: `[packages/sdk-python/src/stagehand/_generated/models.py:26-75]()`  
- Runtime invocation: `[README.md:73-76]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:26-75]`, `[README.md:73-76]()`

---

### extract()
An extraction primitive that pulls structured data from pages by validating results against language-native schemas (Zod in TS, Pydantic in Python, Go structs).

- Ensures type safety and reliability of data extraction with customizable schemas passed to the API method.

**Code pointers:**  
- Generated models and extraction logic: `[packages/sdk-python/src/stagehand/_generated/models.py:1-66]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:1-66]()`

---

### observe()
Used to discover actionable page elements, returning a list of structured `Action` objects describing UI elements.

- Enables the deterministic observe+act pattern where observed actions can be replayed reliably without further inference for speed and cost reduction.

**Code pointers:**  
- Action and observe models: `[packages/sdk-python/src/stagehand/_generated/models.py:107-141]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:107-141]()`

---

### Code Mode vs. Tool Calling
- **Code Mode**: An assistant or user writes a standalone Stagehand script once (using `act`, `extract`, `observe`) for deterministic execution.  
- **Tool Calling**: An LLM interacts live, driving the browser by calling Stagehand APIs step-by-step as external tools, often through MCP or facade layers.

**Code pointers:**  
- Quickstart script workflows: `[README.md:53-89]()`  

Sources: `[README.md:53-89]()`

---

### StagehandBrowser
The main browser handle returned by factory methods such as local launch options or remote browserbase launch.

- Manages one or more browser contexts, connection lifecycle, and provides methods to open pages, control sessions, and shutdown the browser instance.

**Code pointers:**  
- Instantiation examples: `[README.md:58-64]()`  

Sources: `[README.md:58-64]()`

---

### experimentalBatch()
A batch API for executing multiple Stagehand operations in a single combined request to optimize socket round-trips and inference latency.

- Primarily exposed in TypeScript SDK and used internally in advanced workflows.

**Code pointers:**  
- Published package contracts: `[packages/sdk-ts/tests/packageContract.test.ts:1-60]()`  

Sources: `[packages/sdk-ts/tests/packageContract.test.ts:1-60]()`

---

### AISdkClient
Abstracts communication with LLM model providers. Used internally by SDKs to route requests to official APIs or to Browserbase’s Model Gateway.

- Supports multiple LLM providers with pluggable key management and API endpoint overrides.

**Code pointers:**  
- Evaluation framework runner options: `[packages/evals/framework/runner.ts:107-137]()`  

Sources: `[packages/evals/framework/runner.ts:107-137]()`

---

### refs & deepLocator
- **refs** are compact stable references to accessibility tree elements generated by snapshots. They enable fast, robust element targeting without brittle selectors.  
- **deepLocator** is a runtime capability to traverse closed shadow DOMs and Out-of-Process IFrames (OOPIFs) for locating elements more reliably than standard selectors.

**Code pointers:**  
- Protocol schemas for locators: `[packages/sdk-python/src/stagehand/_generated/models.py:50-51]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:50-51]()`

---

## Infrastructure, CLI & Tooling

### Browserbase Cache
A server-side caching layer on Browserbase cloud that stores results of AI calls (`act`, `observe`, `extract`) to dramatically reduce inference costs and speed up repeated runs.

- Managed automatically when running through Browserbase APIs.

**Code pointers:**  
- Caching parameter definitions: `[packages/sdk-python/src/stagehand/_generated/models.py:63-65]()`  

Sources: `[packages/sdk-python/src/stagehand/_generated/models.py:63-65]()`

---

### browse daemon & CLI
The command line interface for browser automation.

- Runs a lightweight daemon to maintain browser sessions, cookie state, and open tabs across CLI commands.  
- Supports commands for snapshotting, element interaction, and cloud resource management.

**Code pointers:**  
- CLI commands and description: `[packages/cli/README.md:23-46]()`  

Sources: `[packages/cli/README.md:23-46]()`

---

### Browse.sh Skills
Cataloged automation skills discoverable and installable via the CLI.

- Each skill teaches the agent how to interact with specific websites or APIs.  
- Skills enable reuse of automation recipes and facilitate agent capability extensions.

**Code pointers:**  
- CLI skill definitions: `[packages/cli/skills/browse/SKILL.md:1-34]()`  

Sources: `[packages/cli/skills/browse/SKILL.md:1-34]()`

---

### install ID
A unique identifier generated and used by the CLI and evaluation systems for telemetry, usage attribution, and diagnostics.

**Code pointers:**  
- Generated models validation: `[packages/sdk-python/tests/test_generated_models.py:1-45]()`  

Sources: `[packages/sdk-python/tests/test_generated_models.py:1-45]()`

---

### Changeset
A multi-package versioning and changelog management tool used throughout the monorepo.

- Stagehand uses Changesets with standard patch/minor/major semver tagging.  
- Ensures coordinated changelogs and version bumps across TypeScript, Python, and Go packages.

**Code pointers:**  
- Generated Pydantic tests: `[packages/sdk-python/tests/test_generated_models.py:53-85]()`  

Sources: `[packages/sdk-python/tests/test_generated_models.py:53-85]()`

---

### Turbo
The monorepo’s high-performance build orchestrator.

- Manages the task dependency graph, ensuring protocol generation occurs before extension and SDK builds.  
- Configured via workspace declarations.

**Code pointers:**  
- Package contract tests: `[packages/sdk-ts/tests/packageContract.test.ts:1-25]()`  

Sources: `[packages/sdk-ts/tests/packageContract.test.ts:1-25]()`

---

### CTRF (Common Test Report Format)
A test reporting format standardized for CI pipelines to unify test summaries and coverage reports.

**Code pointers:**  
- Evaluation TUI command implementation: `[packages/evals/tui/commands/run.ts:1-51]()`  

Sources: `[packages/evals/tui/commands/run.ts:1-51]()`

---

### ast-grep & oxlint
- **ast-grep** is a static analysis tool used to enforce SDK parity rules across TypeScript, Python, and Go.  
- **oxlint** is a performant linter configured in the workspace to enforce consistent code style.

**Code pointers:**  
- Evaluation runner tests: `[packages/evals/tests/tui/run.test.ts:1-30]()`  

Sources: `[packages/evals/tests/tui/run.test.ts:1-30]()`

---

### pnpm catalog, just, and uv
- **pnpm catalog** centrally manages dependency versions for the monorepo’s numerous packages.  
- **just** is a command runner orchestrating dev, build, lint, test, and release workflows.  
- **uv** manages dependency resolution and virtual environments for the Python SDK.

**Code pointers:**  
- Python model tests: `[packages/sdk-python/tests/test_generated_models.py:1-25]()`  

Sources: `[packages/sdk-python/tests/test_generated_models.py:1-25]()`

---

## Evaluation Framework & Benchmarks

### V3Evaluator & Verifier
Core components in the evaluation framework responsible for evaluating agent-generated trajectories against formal rubrics.

- **V3Evaluator** executes test runs using tasks and agents.  
- **Verifier** applies rubric scoring rules and gates to measure success/failure per step or trajectory.

**Code pointers:**  
- Evaluation command tests: `[packages/evals/tests/tui/run.test.ts:1-30]()`  

Sources: `[packages/evals/tests/tui/run.test.ts:1-30]()`

---

### BenchHarness
Interface defining how external agent harnesses integrate into the evaluation system.

- Provides execution APIs to run agents inside eval tasks, exposing Stagehand tools.

**Code pointers:**  
- Evaluation quickstart docs: `[packages/evals/README.md:1-45]()`  

Sources: `[packages/evals/README.md:1-45]()`

---

### Trajectory, Rubric, and ToolSurface
- **Trajectory**: A recorded sequence of agent steps, actions, and states during an eval run.  
- **Rubric**: Defines scoring criteria and metrics to evaluate success/failure of the trajectory.  
- **ToolSurface**: Defines the available agent tools/interfaces used in evaluating the agent's behavior.

**Code pointers:**  
- Evaluation run options and configuration: `[packages/evals/framework/runner.ts:107-137]()`  

Sources: `[packages/evals/framework/runner.ts:107-137]()`

---

### Core Tier
The deterministic tier of evaluation tasks focusing on SDK correctness and reproducibility, separated from agent-based suites.

- Tasks discovered through filesystem auto-discovery.  
- Provides foundational tests to ensure SDK components operate properly.

**Code pointers:**  
- Discovery and task definition in runner: `[packages/evals/framework/runner.ts:164-184]()`  

Sources: `[packages/evals/framework/runner.ts:164-184]()`

---

### Evaluation Datasets & Benchmarks
- **OdysseysBench**, **WebTailBench**, **OnlineMind2Web**, and **HardBenchmark**: Standardized agent evaluation datasets and suites designed to stress-test browser automation reliability.

**Code pointers:**  
- Evaluation bench planner runner: `[packages/evals/README.md:1-45]()`  

Sources: `[packages/evals/README.md:1-45]()`

---

### Braintrust
A telemetry, logging, and tracing platform integrated with Stagehand’s evaluation system.

- Captures detailed logs on eval runs, prompts, conversation states, and token usage.

**Code pointers:**  
- Evaluation runner tracing setup: `[packages/evals/framework/runner.ts:34-44]()`  

Sources: `[packages/evals/framework/runner.ts:34-44]()`

---

## System Architecture Diagrams

### V4 Protocol-First Execution Flow

Mapping the relationship between natural language API calls made by SDK users and the underlying code components managing protocol, runtime, and browser interaction:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Act["stagehand.act('click login')"] --> TS_SDK["Stagehand.create() / SDK Client"]
    end

    subgraph "CodeEntitySpace"
        TS_SDK --> ProtocolGen["Protocol schema: stagehand.v4.json"]
        ProtocolGen -- "JSON-RPC calls" --> ServiceWorker["startStagehandServiceWorker()"]
        ServiceWorker -- "RPC routing" --> Runtime["createStagehandRuntime()"]
        Runtime -- "UnderstudyRuntimePage API" --> DomHandler["Page.goTo(), click(), etc."]
    end

    DomHandler -- "CDP commands/events" --> BrowserAction["Browser/Tab Browser State"]
```

Sources: `[packages/protocol/stagehand.v4.json:1-20]()`, `[README.md:53-89]()`

---

### Integration Facade Architecture

Illustrates integration of external AI frameworks with Stagehand through the facade pattern and MCP transport:

```mermaid
graph BT
    subgraph "NaturalLanguageSpace"
        AgentClaude["ClaudeCode Agent"]
        AgentMastra["Mastra Agent"]
    end

    subgraph "CodeEntitySpace"
        AgentClaude --> StdioServer["stdio-server.ts (MCP Transport)"]
        AgentMastra --> Facade["packages/evals/framework/runner.ts Facade Pattern"]
        StdioServer --> Facade
        Facade --> BenchHarness["BenchHarness.execute() Interface"]
        BenchHarness --> StagehandCore["Stagehand Core SDK"]
    end
```

Sources: `[packages/evals/framework/runner.ts:1-64]()`, `[README.md:53-89]()`

---

## Tooling & Configuration Summary

| Term               | Definition                                                                                            | Code Pointer                                              |
|--------------------|-----------------------------------------------------------------------------------------------------|-----------------------------------------------------------|
| **AISdkClient**    | LLM provider abstraction client used across SDKs for multi-provider model calls.                     | `[packages/evals/framework/runner.ts:107-137]()` |
| **BenchHarness**   | Interface for integrating external agent harnesses into the eval system.                             | `[packages/evals/README.md:1-45]()`          |
| **Braintrust**     | Telemetry and tracing platform for evaluation logs and metrics.                                      | `[packages/evals/framework/runner.ts:34-44]()`      |
| **Core Tier**      | Deterministic evaluation tier focusing on SDK correctness.                                          | `[packages/evals/framework/runner.ts:164-184]()`             |
| **CTRF**           | Common Test Report Format used in CI for unified reporting.                                          | `[packages/evals/tui/commands/run.ts:1-51]()`                                    |
| **CdpConnection**  | Manages WebSocket connections and command routing for Chrome DevTools Protocol.                      | `[packages/protocol/schemas.ts:1-20]()`|
| **FrameRegistry**  | Tracks iframe/OOPIF frame topology for correct DOM and event routing.                                | `[packages/protocol/stagehand.v4.json:113-151]()`  |
| **MCP**            | Model Context Protocol enabling LLM-tool interop over JSON-RPC.                                     | `[packages/cli/README.md:1-46]()`                           |
| **StagehandBrowser**| Main browser session handle returned by factory functions.                                         | `[README.md:58-64]()`                                          |
| **ToolSurface**    | Declares agent tool boundaries and interface for evaluation.                                        | `[packages/evals/framework/runner.ts:107-137]()`                      |
| **Trajectory**     | Recorded agent execution path during eval runs.                                                    | `[packages/evals/framework/runner.ts:1-64]()`          |
| **Verifier**       | Evaluates and scores trajectories using Rubrics within the eval framework.                          | `[packages/evals/tests/tui/run.test.ts:1-30]()`   |
| **deepLocator**    | Locator that traverses closed Shadow DOMs and OOPIF frames for robust element targeting.            | `[packages/sdk-python/src/stagehand/_generated/models.py:50-51]()`                    |
| **experimentalBatch**| Batch API in TS SDK to execute multiple browser operations in one request.                        | `[packages/sdk-ts/tests/packageContract.test.ts:1-60]()`       |
| **oxlint**         | High-performance linter configured for Stagehand codebase consistency and style.                   | `[packages/evals/tests/tui/run.test.ts:1-30]()`                                       |
| **stdio-server**   | Standard I/O JSON-RPC transport server for MCP integrations with external agent frameworks.         | `[packages/cli/README.md:1-46]()`                           |
| **pnpm catalog**   | Central dependency version management in the monorepo.                                            | `[packages/sdk-python/tests/test_generated_models.py:1-25]()`                             |
| **just**           | Command runner used to orchestrate builds, tests, linting, and releases.                          | `[packages/sdk-python/tests/test_generated_models.py:1-25]()`                                    |
| **uv**             | Python environment and dependency manager used in Python SDK workflows.                             | `[packages/sdk-python/tests/test_generated_models.py:1-25]()`                                    |

---

# End of Glossary

Sources:  
- [README.md:53-89]()  
- [packages/cli/skills/browse/SKILL.md:1-34]()  
- [packages/cli/README.md:1-46]()  
- [packages/evals/README.md:1-45]()  
- [packages/evals/framework/runner.ts:1-184]()  
- [packages/evals/tests/tui/run.test.ts:1-30]()  
- [packages/sdk-python/src/stagehand/_generated/models.py:26-141]()  
- [packages/protocol/stagehand.v4.json:1-151]()  
- [packages/protocol/schemas.ts:1-46]()  
- [packages/sdk-ts/tests/packageContract.test.ts:1-60]()  
- [packages/sdk-python/tests/test_generated_models.py:1-85]()  
- [packages/evals/tui/commands/run.ts:1-51]()