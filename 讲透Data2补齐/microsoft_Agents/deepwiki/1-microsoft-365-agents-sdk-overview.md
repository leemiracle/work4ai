<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Agents · page 1 Microsoft 365 Agents SDK Overview · fetched 2026-11-22 -->

# Microsoft 365 Agents SDK Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-configuration-schema.yml](.github/workflows/validate-configuration-schema.yml)
- [README.md](README.md)
- [agent-plugins/agents-for-js/skills/agents-sdk-to-prod/SKILL.md](agent-plugins/agents-for-js/skills/agents-sdk-to-prod/SKILL.md)
- [agent-plugins/agents-for-js/skills/agents-sdk-to-prod/references/readiness-matrix.md](agent-plugins/agents-for-js/skills/agents-sdk-to-prod/references/readiness-matrix.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-to-prod/SKILL.md](agent-plugins/agents-for-net/skills/agents-sdk-to-prod/SKILL.md)
- [agent-plugins/agents-for-net/skills/agents-sdk-to-prod/references/readiness-matrix.md](agent-plugins/agents-for-net/skills/agents-sdk-to-prod/references/readiness-matrix.md)
- [agent-plugins/agents-for-python/skills/agents-sdk-to-prod/SKILL.md](agent-plugins/agents-for-python/skills/agents-sdk-to-prod/SKILL.md)
- [agent-plugins/agents-for-python/skills/agents-sdk-to-prod/references/readiness-matrix.md](agent-plugins/agents-for-python/skills/agents-sdk-to-prod/references/readiness-matrix.md)
- [docs/README.md](docs/README.md)
- [samples/README.md](samples/README.md)
- [samples/dotnet/production-reference/README.md](samples/dotnet/production-reference/README.md)
- [samples/nodejs/production-reference/README.md](samples/nodejs/production-reference/README.md)
- [samples/python/production-reference/README.md](samples/python/production-reference/README.md)
- [samples/shared/production-reference/readiness-matrix.md](samples/shared/production-reference/readiness-matrix.md)
- [schema/.npmrc](schema/.npmrc)
- [schema/README.md](schema/README.md)
- [schema/agents-configuration.schema.json](schema/agents-configuration.schema.json)
- [schema/examples/host-and-authorization.json](schema/examples/host-and-authorization.json)
- [schema/examples/minimal.json](schema/examples/minimal.json)
- [schema/package-lock.json](schema/package-lock.json)
- [schema/package.json](schema/package.json)
- [schema/tests/configuration-schema.test.mjs](schema/tests/configuration-schema.test.mjs)
- [schema/tests/invalid/cases.json](schema/tests/invalid/cases.json)

</details>



## Purpose and Scope

This document provides a high-level overview of the Microsoft 365 Agents SDK repository (`https://github.com/microsoft/Agents`), introducing its multi-language SDK implementations, protocol specifications, agent plugins and skills, sample applications, schema tooling, and automation infrastructure. The SDK enables developers to build AI-agnostic conversational agents that deploy seamlessly across multiple channels such as Microsoft 365 Copilot, Microsoft Teams, and web applications.

As a parent page, this document outlines the fundamental structure and architecture of the repository. For deep technical details, refer to the following child pages:
- **Core Concepts**: [Core Concepts](#1.1) — Agent containers, channels, activities, turn context/state, and agentic patterns.
- **System Architecture**: [System Architecture](#1.2) — Layered architecture from protocol specifications through hosting packages to deployment channels.
- **SDK Language Implementations**: [SDK Language Implementations](#1.3) — Overview of .NET, JavaScript, and Python SDK packages and cross-language consistency.
- **Repository Layout and Contribution Workflow**: [Repository Layout and Contribution Workflow](#1.4) — Top-level directories (`samples/`, `specs/`, `schema/`, `agent-plugins/`, `automation/`, `experimental/`, `docs/`) and contribution standards.

Sources: [README.md:1-28](), [samples/README.md:1-9]()

---

## Core Concepts Overview

The Microsoft 365 Agents SDK centers around the `AgentApplication` container class, which manages incoming message and event activities, turn context, state persistence, and routing. Agents interact with users across various channels using a standardized activity protocol, maintaining conversation and user state via storage abstractions like `MemoryStorage` or durable blob stores. Developers retain the flexibility to incorporate any AI service or orchestration framework while relying on the SDK for lifecycle and channel protocol handling.

For complete definitions of agents, channels, activities, turn context/state, and agentic patterns, see [Core Concepts](#1.1).

Sources: [README.md:7-12]()

---

## System Architecture Overview

The SDK architecture is structured into clear layers, spanning low-level protocol specifications, core SDK hosting packages, language-specific runtime adapters (such as ASP.NET Core middleware, Express.js integration, and `aiohttp`), and external AI service integrations. 

Below is a diagram illustrating the mapping between natural language architectural concepts and the underlying code entities:

Diagram: System Architecture and Code Entity Mapping
```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        Protocol["Protocol & Specifications"]
        Container["Agent Container"]
        Hosting["Language Hosting"]
        AI["AI Orchestration"]
    end

    subgraph CodeSpace["Code Entity Space"]
        Specs["Protocol Definitions<br/>specs/activity/"]
        AppClass["AgentApplication Class<br/>Microsoft.Agents.Builder / agents-hosting"]
        HostPkg["Hosting Middleware<br/>Microsoft.Agents.Hosting.AspNetCore / Express / aiohttp"]
        AISvc["AI Services Integration<br/>Semantic Kernel / Azure AI / LangChain"]
    end

    Protocol --> Specs
    Container --> AppClass
    Hosting --> HostPkg
    AI --> AISvc
```

For detailed architectural layering, protocol specifications, and deployment boundaries, see [System Architecture](#1.2).

Sources: [README.md:1-12](), [docs/README.md:1-6]()

---

## SDK Language Implementations Overview

The Microsoft 365 Agents SDK provides first-class support for three major programming languages, maintained across dedicated repositories that share common protocol semantics and architectural patterns:
- **C# / .NET**: NuGet packages rooted under `Microsoft.Agents.*`, leveraging `Microsoft.Agents.Hosting.AspNetCore` and native dependency injection.
- **JavaScript / TypeScript**: npm packages under `@microsoft/agents-*`, built for Node.js with Express and TypeScript support.
- **Python**: PyPI packages under `agents-*`, utilizing asynchronous `aiohttp` hosting patterns.

For language-specific package structures, project layouts, and getting-started guides, see [SDK Language Implementations](#1.3).

Sources: [README.md:19-29]()

---

## Repository Layout and Contribution Workflow Overview

The repository is organized into distinct top-level directories to manage samples, specifications, tooling, and AI coding assistant plugins:
- `samples/`: Multi-language sample applications ranging from quickstarts to production-reference architectures.
- `specs/`: Canonical specifications for the Activity Protocol and related schemas.
- `schema/`: JSON schema tooling and validation tests for agent configuration (`agents-configuration.schema.json`).
- `agent-plugins/`: AI coding assistant plugins (`agents-sdk-common`, `agents-for-js`, `agents-for-net`, `agents-for-python`) containing deep SDK knowledge and provisioning skills.
- `automation/`: CLI tools and workflows for sample synchronization and CI validation.
- `experimental/`: Bicep scripts and helper utilities for Azure bot provisioning and Entra identity setup.
- `docs/`: Production readiness documentation and integration guides.

Contributions follow standard GitHub workflows, supported by automated configuration schema validation [/.github/workflows/validate-configuration-schema.yml](), issue templates, and `CODEOWNERS`. For complete details on directory mapping and contribution guidelines, see [Repository Layout and Contribution Workflow](#1.4).

Sources: [README.md:30-68](), [.github/workflows/validate-configuration-schema.yml:1-15]()

---

