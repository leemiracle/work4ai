<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/call/action.yml](.github/actions/call/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/graphql-inspector.yml](.github/graphql-inspector.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [sdk/go/go.mod](sdk/go/go.mod)
- [sdk/go/go.sum](sdk/go/go.sum)

</details>



## Purpose and Scope

Dagger is an open-source platform for automating software delivery: it runs workflows locally, in CI, or in the cloud, and is designed to make those workflows programmable, repeatable, and observable. Its system API provides composable operations for containers, filesystems, secrets, Git repositories, and network tunnels. [README.md:1-5]()[README.md:11-25]()

This page introduces Dagger’s role as a workflow runtime and summarizes the features and use cases that connect its CLI, SDKs, modules, and execution engine. For details on the underlying concepts, see [Key Concepts](#1.1); for the system’s components and their relationships, see [Architecture Overview](#1.2).

Sources: [README.md:1-5](), [README.md:11-25]()

## Primary Use Cases

### AI Agents

Dagger’s programmable API and module functions provide building blocks for workflow automation. The repository’s dependencies include SDKs for Anthropic and OpenAI, as well as libraries for the Model Context Protocol (MCP); this indicates support for integrating with LLM and tool ecosystems. For details on Dagger’s agent and LLM concepts, see [Key Concepts](#1.1). [go.mod:30-33]()[go.mod:113-127]()

### CI/CD Pipelines

Dagger is designed to run software-delivery workflows consistently on developer machines, CI servers, and cloud infrastructure. Its GitHub Actions call action invokes `dagger ... call` with configurable workspace and module inputs, while the publishing workflow uses that action to run a release function. For details on the project’s CI/CD workflows, see [Build and Release Process](#8). [README.md:3-5]()[.github/actions/call/action.yml:4-18]()[.github/workflows/publish.yml:46-59]()

Sources: [README.md:3-5](), [go.mod:30-33](), [go.mod:113-127](), [.github/actions/call/action.yml:4-18](), [.github/workflows/publish.yml:46-59]()

## Key Features

### Containerized Execution

Dagger runs tools in containers and composes operations into workflows. The README describes the runtime as local-first: workflows can run on a laptop, in an AI sandbox, on a CI server, or on cloud infrastructure, with a container runtime as the stated requirement. [README.md:15-19]()

### Universal Type System

Dagger exposes a cross-language system API whose operations are typed and composable. Its SDKs are generated from the API schema, and typed artifacts can cross SDK-language and module boundaries without serialization. The repository’s Go SDK is maintained as a local replacement for the `dagger.io/dagger` module used by the root module. [README.md:25-29]()[go.mod:5-13]()

### Incremental Caching

Operations are keyed by their inputs, so a change can limit reruns to affected operations. The README describes caching as content-addressed and automatic across local runs and CI. [README.md:19-20]()[README.md:31-33]()

### Observability

Dagger operations emit OpenTelemetry spans; the README also describes granular logs and metrics, a live terminal UI, and export to OTel-compatible backends. This makes tracing part of the workflow runtime rather than an external add-on. [README.md:21-21]()[README.md:35-35]()

Sources: [README.md:15-21](), [README.md:25-33](), [README.md:35-35](), [go.mod:5-13]()

## System Architecture

At a high level, users interact with Dagger through its CLI and language SDKs. Those interfaces expose the system API; the engine executes the resulting workflows. The repository’s Go module configuration connects the root codebase to the local Go SDK, while the README describes the SDKs as generated from the API schema. For details, see [Architecture Overview](#1.2). [README.md:25-28]()[go.mod:1-13]()

### Concept-to-Code Map: Workflow Interfaces

This diagram associates user-facing concepts with identifiable repository files and symbols. It is a navigation aid, not a complete call graph. [README.md:15-21]()[README.md:25-35]()[.github/actions/call/action.yml:4-18]()[.github/actions/call/action.yml:73-101]()

```mermaid
flowchart LR
    User["Workflow author"] --> API["System API"]
    API --> Ops["Typed and composable operations"]
    Ops --> Runtime["Container runtime"]
    User --> CLI["dagger call"]
    CLI --> Action[".github/actions/call/action.yml"]
    Action --> Invoke["dagger ... call"]
    Invoke --> Workflow[".github/workflows/publish.yml"]
    Workflow --> Release["release publish"]
    API --> SDK["SDKs generated from API schema"]
    SDK --> GoSDK["sdk/go"]
```

Sources: [README.md:15-21](), [README.md:25-35](), [.github/actions/call/action.yml:4-18](), [.github/actions/call/action.yml:73-101](), [.github/workflows/publish.yml:46-59](), [go.mod:10-13]()

### Concept-to-Code Map: Reusable Workflows and Publishing

Dagger’s own publishing workflow illustrates how a reusable module function can be invoked from CI: `.github/workflows/publish.yml` calls the `dagger call` action with a workspace, function, and release credentials. The action supports selecting a workspace and module, and executes the requested function through the CLI. [ .github/actions/call/action.yml:4-18]()[.github/actions/call/action.yml:73-101]()[.github/workflows/publish.yml:46-74]()

```mermaid
flowchart TD
    Push["GitHub push or tag"] --> PublishWorkflow[".github/workflows/publish.yml"]
    PublishWorkflow --> CallAction[".github/actions/call/action.yml"]
    CallAction --> CLI["dagger"]
    CLI --> Call["call"]
    Call --> ReleaseFunction["release publish"]
    ReleaseFunction --> Report["Publish report"]
```

Sources: [.github/workflows/publish.yml:1-14](), [.github/workflows/publish.yml:46-74](), [.github/actions/call/action.yml:73-101]()

## Core Workflow Model

Dagger workflows compose typed operations over inputs such as containers, filesystems, secrets, and Git repositories. The README describes operations as incremental and artifacts as typed; together, these properties support reusable workflows whose results can be cached and inspected. For definitions of the objects and execution model, see [Key Concepts](#1.1). [README.md:19-20]()[README.md:25-31]()

| Concern | High-level role |
|---|---|
| Composable API | Typed operations combine containers, filesystems, secrets, Git repositories, and other system resources. |
| SDKs | Language-specific interfaces are generated from the API schema. |
| Caching | Input-keyed operations support incremental execution across local and CI runs. |
| Observability | OpenTelemetry spans, logs, and metrics provide visibility into workflow execution. |

[README.md:25-35]()

Modules and functions extend the system with reusable workflow logic, while the CLI and SDKs provide ways to invoke it. The repository’s GitHub Actions call action is one concrete example of invoking a Dagger function in CI. For the details of modules, functions, and related concepts, see [Key Concepts](#1.1). [README.md:15-16]()[.github/actions/call/action.yml:4-18]()[.github/actions/call/action.yml:88-101]()

Sources: [README.md:15-20](), [README.md:25-35](), [.github/actions/call/action.yml:4-18](), [.github/actions/call/action.yml:88-101]()

---

