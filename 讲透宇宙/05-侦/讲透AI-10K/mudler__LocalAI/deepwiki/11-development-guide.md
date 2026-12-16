<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 11 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/adding-backends.md](.agents/adding-backends.md)
- [.agents/ai-coding-assistants.md](.agents/ai-coding-assistants.md)
- [.agents/api-endpoints-and-auth.md](.agents/api-endpoints-and-auth.md)
- [.agents/building-and-testing.md](.agents/building-and-testing.md)
- [.agents/coding-style.md](.agents/coding-style.md)
- [.agents/localai-assistant-mcp.md](.agents/localai-assistant-mcp.md)
- [.air.toml](.air.toml)
- [.golangci.yml](.golangci.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backend/go/sam3-cpp/CMakeLists.txt](backend/go/sam3-cpp/CMakeLists.txt)
- [backend/go/sam3-cpp/cpp/gosam3.cpp](backend/go/sam3-cpp/cpp/gosam3.cpp)
- [backend/go/sam3-cpp/cpp/gosam3.h](backend/go/sam3-cpp/cpp/gosam3.h)
- [core/cli/mcp_server.go](core/cli/mcp_server.go)
- [core/http/endpoints/mcp/executor.go](core/http/endpoints/mcp/executor.go)
- [core/http/endpoints/mcp/localai_assistant.go](core/http/endpoints/mcp/localai_assistant.go)
- [core/schema/gallery-model.schema.json](core/schema/gallery-model.schema.json)
- [core/services/localaitools/server.go](core/services/localaitools/server.go)
- [core/services/localaitools/user.go](core/services/localaitools/user.go)
- [core/services/studio/assistant.go](core/services/studio/assistant.go)
- [core/services/studio/clientfiles.go](core/services/studio/clientfiles.go)
- [core/services/studio/localaigroups_test.go](core/services/studio/localaigroups_test.go)
- [docs/content/reference/_index.md](docs/content/reference/_index.md)

</details>



This page serves as the high-level parent guide for contributing to LocalAI, providing resources for setting up the development environment, running tests, implementing backends and endpoints, managing model galleries, and maintaining documentation. 

For detailed, deep-dive information, please refer to the specific child pages linked throughout this guide.

## Repository Layout and Workflow

LocalAI is structured around a core application runtime, an API layer built on Echo, a gallery catalog system, gRPC backends, and a React-based web UI. Development orchestration is managed primarily via the root `Makefile` [CONTRIBUTING.md:31-92]().

The following diagram bridges high-level contribution intents in Natural Language Space with specific `Makefile` targets and code entities in Code Entity Space.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Task1["Add_New_Feature"]
        Task2["Add_New_Backend"]
        Task3["Update_API"]
    end

    subgraph "CodeEntitySpace"
        M_build["make build"]
        M_dev["make build-dev"]
        M_proto["make protogen-go"]
        M_backend["make backends/<name>"]
        
        AIR[".air.toml"]
        B_PROTO["backend/backend.proto"]
        CORE_HTTP["core/http/routes/"]
    end

    Task1 --> M_build
    Task1 --> M_dev
    Task2 --> B_PROTO
    Task2 --> M_backend
    Task3 --> CORE_HTTP
    Task3 --> M_proto

    M_dev -- "uses" --> AIR
    M_proto -- "compiles" --> B_PROTO
```

Sources: [CONTRIBUTING.md:86-112](), [AGENTS.md:21-25](), [.air.toml:1-8]()

## Testing

LocalAI maintains robust testing layers across unit, integration, and end-to-end suites to guarantee stability across various hardware accelerators and platforms [.agents/building-and-testing.md:1-21](). Core Go packages use Ginkgo BDD suites [.agents/coding-style.md:45-52](), and strict coverage ratchets prevent regressions [.agents/building-and-testing.md:19-31]().

For details, see [Testing](#11.1).

Sources: [CONTRIBUTING.md:17](), [.agents/building-and-testing.md:1-38](), [.agents/coding-style.md:45-52]()

## Adding Custom Backends

Backends are isolated gRPC servers implementing `backend/backend.proto` that handle model inference across Python, Go, and C++ [.agents/adding-backends.md:1-13](). Contributors integrating new backends must adhere to structured checklists, container image build rules, and importer bindings [.agents/adding-backends.md:1-36]().

For details, see [Adding Custom Backends](#11.2).

Sources: [.agents/adding-backends.md:1-100](), [backend/backend.proto]()

## Contributing Models to Gallery

The model gallery allows users to pull pre-configured models and backends using URIs and catalog definitions stored in `gallery/index.yaml`. Contributions require strict adherence to metadata schemas, checksum or signature verification rules, and variant linting invariants [.agents/adding-gallery-models.md:1-10]().

For details, see [Contributing Models to Gallery](#11.3).

Sources: [.agents/adding-gallery-models.md:1-10](), [core/schema/gallery-model.schema.json:1-79]()

## Documentation System

Documentation is generated via Hugo from files located under `docs/content/` [.agents/coding-style.md:74-76](). LocalAI enforces a strict "docs-with-code" rule, requiring documentation updates for user-facing changes to be submitted within the same pull request [AGENTS.md:48]().

For details, see [Documentation System](#11.4).

Sources: [AGENTS.md:41-48](), [.agents/coding-style.md:74-83]()

## API Endpoints and Auth Development

LocalAI exposes its REST surface via Echo, integrating global authentication middleware, per-feature access controls, and administrative guards [.agents/api-endpoints-and-auth.md:9-16](). New endpoints must advertise their capabilities across multiple registries including Swagger tags, the instruction registry, and the in-process MCP admin tools [AGENTS.md:49-50]().

The following diagram outlines how API development tasks map to their respective code entities and registries:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AddEndpoint["Add_New_Endpoint"]
        AddFeature["Add_Feature_Flag"]
        AddAdminTool["Expose_Admin_Tool_MCP"]
    end

    subgraph "CodeEntitySpace"
        Handlers["core/http/endpoints/localai/"]
        Routes["core/http/routes/localai.go"]
        Features["core/http/auth/features.go"]
        MCPTools["core/services/localaitools/"]
    end

    AddEndpoint --> Handlers
    AddEndpoint --> Routes
    AddFeature --> Features
    AddAdminTool --> MCPTools
```

For details, see [API Endpoints and Auth Development](#11.5).

Sources: [AGENTS.md:49-50](), [.agents/api-endpoints-and-auth.md:21-48](), [.agents/localai-assistant-mcp.md:17-21]()

## Development Environment

LocalAI supports fully containerized development via VS Code Dev Containers and reproducible builds via Nix flakes. Code styling, logging standards using `github.com/mudler/xlog` [.agents/coding-style.md:41-44](), and AI coding assistant integrations are strictly enforced during code reviews and CI checks [AGENTS.md:7-15]().

For details, see [Development Environment](#11.6).

Sources: [CONTRIBUTING.md:106-112](), [.agents/coding-style.md:1-44]()

## AI-Assisted Contributions Policy

LocalAI follows the Linux kernel project guidelines for AI coding assistants [.agents/ai-coding-assistants.md:6-8](). Contributors using AI tools must properly attribute them using an `Assisted-by` commit trailer while ensuring that human submitters retain full responsibility for code review and testing [.agents/ai-coding-assistants.md:38-46,86-105](). AI agents are strictly prohibited from adding `Signed-off-by` DCO tags [.agents/ai-coding-assistants.md:38-46]().

Sources: [AGENTS.md:7-15](), [.agents/ai-coding-assistants.md:1-135]()

---

