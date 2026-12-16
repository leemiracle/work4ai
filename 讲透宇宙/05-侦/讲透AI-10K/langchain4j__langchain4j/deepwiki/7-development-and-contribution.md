<!-- source: DeepWiki mcp.deepwiki.com · repo langchain4j/langchain4j · page 7 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/docs-update-chatbot.yaml](.github/workflows/docs-update-chatbot.yaml)
- [.github/workflows/docs-update-version.yaml](.github/workflows/docs-update-version.yaml)
- [.github/workflows/docs.yaml](.github/workflows/docs.yaml)
- [.github/workflows/langchain4j-github-bot-lint.yml](.github/workflows/langchain4j-github-bot-lint.yml)
- [.github/workflows/main.yaml](.github/workflows/main.yaml)
- [.github/workflows/nightly_jdk17.yaml](.github/workflows/nightly_jdk17.yaml)
- [.github/workflows/nightly_jdk21.yaml](.github/workflows/nightly_jdk21.yaml)
- [.github/workflows/nightly_jdk25.yaml](.github/workflows/nightly_jdk25.yaml)
- [.github/workflows/nightly_oracle.yaml](.github/workflows/nightly_oracle.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/snapshot_release.yaml](.github/workflows/snapshot_release.yaml)
- [.github/workflows/split-package-detection.yaml](.github/workflows/split-package-detection.yaml)
- [.github/workflows/update-versions-next-dev-iteration.yaml](.github/workflows/update-versions-next-dev-iteration.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This section provides guidance for developers who want to contribute to the LangChain4j project. It covers the development infrastructure, build system, testing practices, CI/CD workflows, and code quality standards that contributors should understand. LangChain4j follows strict guidelines to maintain Java 17 compatibility, minimize dependencies, and ensure high test coverage for all integrations.

For detailed information about specific topics:
- Building the project locally and running tests: see [Building and Testing](#7.1)
- Understanding the CI/CD workflows and release process: see [CI/CD and Release Process](#7.2)
- Documentation structure and contributing to docs: see [Documentation System](#7.3)
- Code formatting and quality tools: see [Code Quality and Standards](#7.4)

**Sources:** [CONTRIBUTING.md:1-18]()

## Contribution Workflow

The project requires contributors to follow specific standards to maintain the quality and stability of the framework.

### Contribution Guidelines
*   **Java Version**: Keep the code compatible with **Java 17** [CONTRIBUTING.md:8-8]().
*   **Dependencies**: Avoid adding new dependencies. Use the `langchain4j-http-client` and Jackson for new integrations if no official SDK is available [CONTRIBUTING.md:9-10]().
*   **Backward Compatibility**: Avoid making breaking changes. Mark old entities as `@Deprecated` and ensure they remain functional [CONTRIBUTING.md:14-14]().
*   **Testing**: Unit and/or integration tests are mandatory for every change [CONTRIBUTING.md:11-11](). Tests should cover both positive and negative scenarios [CONTRIBUTING.md:12-12]().
*   **PR Status**: Open Pull Requests as "Ready for Review" rather than "Draft" [CONTRIBUTING.md:26-26]().

### New Integrations
New model or embedding store integrations should generally be submitted to the [langchain4j-community](https://github.com/langchain4j/langchain4j-community) repository first [CONTRIBUTING.md:5-5](), [CONTRIBUTING.md:41-41](), [CONTRIBUTING.md:54-54]().

**Sources:** [CONTRIBUTING.md:1-65]()

## Project Structure for Contributors

### Module Organization

```mermaid
graph TB
    subgraph "Root Level"
        AGG["langchain4j aggregator<br/>(pom.xml)"]
    end
    
    subgraph "Core Infrastructure"
        PARENT["langchain4j-parent<br/>Build configuration"]
        BOM["langchain4j-bom<br/>Version management"]
        CORE["langchain4j-core<br/>Core abstractions"]
        IMPL["langchain4j<br/>Implementations"]
    end
    
    subgraph "Integration Modules"
        PROVIDERS["Model Providers<br/>(openai, anthropic, gemini, etc)"]
        STORES["Vector Stores<br/>(pinecone, pgvector, etc)"]
        MCP["langchain4j-mcp<br/>Model Context Protocol"]
        EMB["embeddings<br/>In-process embedding models"]
    end
    
    subgraph "Internal & Tooling"
        IT["integration-tests<br/>Cross-module testing"]
        DOC_BOT["internal/langchain4j-docu-chatbot-updater<br/>Docs automation"]
    end
    
    AGG --> PARENT
    AGG --> BOM
    AGG --> CORE
    AGG --> IMPL
    AGG --> PROVIDERS
    AGG --> STORES
    AGG --> MCP
    AGG --> EMB
    AGG --> IT
    AGG --> DOC_BOT
```

**Sources:** [CONTRIBUTING.md:42-59](), [.github/workflows/release.yaml:106-151]()

### Bridging Concepts to Code

The following diagram maps high-level contribution requirements and CI/CD triggers to the specific code entities and files that govern them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        PR["Pull Request"]
        NIGHTLY["Nightly Builds"]
        FORMAT["Code Formatting"]
        VERSION["Version Updates"]
    end

    subgraph "Code Entity Space"
        MAIN_CI[".github/workflows/main.yaml"]
        NIGHTLY_21[".github/workflows/nightly_jdk21.yaml"]
        SPOTLESS["mvn spotless:apply"]
        VERSION_WF[".github/workflows/update-versions-next-dev-iteration.yaml"]
        POM_PROP["langchain4j.stable.version"]
    end

    PR --> MAIN_CI
    NIGHTLY --> NIGHTLY_21
    FORMAT --> SPOTLESS
    VERSION --> VERSION_WF
    VERSION_WF --> POM_PROP
```

**Sources:** [.github/workflows/main.yaml:16-28](), [.github/workflows/nightly_jdk21.yaml:1-5](), [CONTRIBUTING.md:30-30](), [.github/workflows/update-versions-next-dev-iteration.yaml:51-52]()

## Testing Infrastructure Overview

Integration tests are the backbone of LangChain4j's reliability. New integrations must extend standard test suites to ensure consistency across providers.

### Standard Test Suites
| Integration Type | Base Test Class | Purpose |
| :--- | :--- | :--- |
| **Chat Models** | `AbstractChatModelIT` | Verifies basic chat completion [CONTRIBUTING.md:43-43]() |
| **Streaming** | `AbstractStreamingChatModelIT` | Verifies token-by-token delivery [CONTRIBUTING.md:43-43]() |
| **Embedding Models**| `AbstractEmbeddingModelIT` | Verifies embedding requests and listeners [CONTRIBUTING.md:44-44]() |
| **Tools** | `AbstractAiServiceWithToolsIT` | Verifies function calling loops [CONTRIBUTING.md:45-45]() |
| **JSON Schema** | `AbstractAiServiceWithJsonSchemaIT` | Verifies structured output [CONTRIBUTING.md:46-46]() |
| **Vector Stores** | `EmbeddingStoreIT` | Verifies basic CRUD and search [CONTRIBUTING.md:56-56]() |
| **Metadata Filter** | `EmbeddingStoreWithFilteringIT` | Verifies metadata filtering logic [CONTRIBUTING.md:56-56]() |
| **Store Removal** | `EmbeddingStoreWithRemovalIT` | Verifies deletion operations [CONTRIBUTING.md:57-57]() |

### Integration Testing with Secrets
Integration tests (`IT.java`) often require API keys. The CI pipeline defines these for major providers, including `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, and `GOOGLE_AI_GEMINI_API_KEY` [.github/workflows/nightly_jdk21.yaml:118-156](). Some tests use `EnabledIfEnvironmentVariable` to check for these tokens [CONTRIBUTING.md:13-13]().

**Sources:** [CONTRIBUTING.md:13-13](), [CONTRIBUTING.md:43-57](), [.github/workflows/nightly_jdk21.yaml:118-156]()

## Release and Documentation Process

### Release Workflow
The release process is managed via GitHub Actions and coordinates:
1.  **Versioning**: Managing `langchain4j.stable.version` and `langchain4j.beta.version` properties [.github/workflows/release.yaml:97-119]().
2.  **Phased Deployment**: Releasing core/parent, then in-process embeddings, then remaining modules [.github/workflows/release.yaml:121-162]().
3.  **Synchronization**: Triggering downstream releases and version updates in `langchain4j-spring` [.github/workflows/snapshot_release.yaml:62-68](), [.github/workflows/update-versions-next-dev-iteration.yaml:97-104]().

### Documentation System
Documentation is built with Docusaurus and hosted at `docs/docs`.
- **Build and Deploy**: Managed by `docs.yaml`, which also generates Javadoc [.github/workflows/docs.yaml:1-37]().
- **Version Automation**: The `docs-update-version.yaml` workflow automates version replacement across the documentation site [.github/workflows/docs-update-version.yaml:42-53]().

**Sources:** [CONTRIBUTING.md:28-29](), [.github/workflows/release.yaml:1-162](), [.github/workflows/docs.yaml:1-57](), [.github/workflows/docs-update-version.yaml:32-58]()

## Code Quality Standards

Contributors must run quality checks locally before submitting:
*   **Spotless**: Use `mvn spotless:check` and `mvn spotless:apply` for formatting [CONTRIBUTING.md:30-30]().
*   **Dependency Analysis**: Use `mvn dependency:analyze` to identify unnecessary dependencies [CONTRIBUTING.md:10-10]().
*   **Split Package Detection**: JPMS compatibility is verified by checking for split packages across modules [.github/workflows/split-package-detection.yaml:1-35]().

---

For detailed information on specific development topics, refer to the sub-pages:
- [Building and Testing](#7.1)
- [CI/CD and Release Process](#7.2)
- [Documentation System](#7.3)
- [Code Quality and Standards](#7.4)

---

