<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · page 9 Testing and Quality Assurance · fetched 2026-11-13 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/python-toolchain.env](.github/python-toolchain.env)
- [.github/scripts/auto-approve-community.test.mjs](.github/scripts/auto-approve-community.test.mjs)
- [.github/workflows/auto-approve-community.yml](.github/workflows/auto-approve-community.yml)
- [.github/workflows/build-python-preview.yml](.github/workflows/build-python-preview.yml)
- [.github/workflows/dojo-e2e.yml](.github/workflows/dojo-e2e.yml)
- [.github/workflows/lint-release-workflows.yml](.github/workflows/lint-release-workflows.yml)
- [.github/workflows/lint-typescript.yml](.github/workflows/lint-typescript.yml)
- [.github/workflows/package-licenses.yml](.github/workflows/package-licenses.yml)
- [.github/workflows/prepare-release.yml](.github/workflows/prepare-release.yml)
- [.github/workflows/publish-commit.yml](.github/workflows/publish-commit.yml)
- [.github/workflows/publish-python-preview.yml](.github/workflows/publish-python-preview.yml)
- [.github/workflows/publish-release.yml](.github/workflows/publish-release.yml)
- [.github/workflows/test-auto-approve-community.yml](.github/workflows/test-auto-approve-community.yml)
- [.github/workflows/test-release-scripts.yml](.github/workflows/test-release-scripts.yml)
- [.github/workflows/typecheck-typescript.yml](.github/workflows/typecheck-typescript.yml)
- [.github/workflows/unit-dotnet-sdk.yml](.github/workflows/unit-dotnet-sdk.yml)
- [.github/workflows/unit-python-sdk.yml](.github/workflows/unit-python-sdk.yml)
- [.github/workflows/unit-ruby-sdk.yml](.github/workflows/unit-ruby-sdk.yml)
- [.github/workflows/unit-typescript-sdk.yml](.github/workflows/unit-typescript-sdk.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)

</details>



This page provides a high-level overview of the testing, continuous integration, release automation, and quality assurance framework for the AG-UI repository. It outlines testing strategies, CI/CD pipelines, security gates, and validation processes spanning a multi-language polyglot repository.

As a parent page, this document connects the core validation components conceptually and operationally. For detailed technical specifications and configuration guides, refer to the linked child pages.

---

## Testing Landscape Overview

Testing in AG-UI is layered across dependency management, monorepo orchestration, end-to-end user journeys, SDK unit tests, and security scanning:

| Category | Tools / Frameworks | Scope | Location / Notes |
| :--- | :--- | :--- | :--- |
| Dependency Management | `pnpm`, `uv`, `Gradle`, `Maven`, `Bundler` | Lockfile synchronization & workspace integrity | `pnpm-lock.yaml`, `uv.lock`, `build.gradle`, `pom.xml` |
| Monorepo Task Runner | `Nx` | Orchestrating builds, tests, and lint tasks | `package.json`, `nx.json` |
| End-to-End (E2E) Testing | Playwright | Integration testing across Dojo UI and backends | `apps/dojo/e2e/`, [.github/workflows/dojo-e2e.yml:1-30]() |
| Unit Testing (TypeScript) | Vitest, Node test runner | Protocol packages, client libraries, encoders | [.github/workflows/unit-typescript-sdk.yml:1-40]() |
| Unit Testing (Python) | `pytest`, `unittest`, `uv` | Python SDK core, integrations, cross-runtime parity | [.github/workflows/unit-python-sdk.yml:1-35]() |
| Workflow Linting & Security | `actionlint`, `shellcheck`, `zizmor` | Workflow syntax validation & static analysis | [.github/workflows/lint-release-workflows.yml:1-45](), [.github/workflows/zizmor.yml:1-35]() |

The diagram below bridges natural language testing concepts to their corresponding code entities in the repository:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Concept_E2E["End-to-End Testing"]
        Concept_UnitTS["TypeScript Unit Testing"]
        Concept_UnitPY["Python Unit Testing"]
        Concept_Security["Security Static Analysis"]
    end

    subgraph "Code_Entity_Space"
        Wf_DojoE2E[".github/workflows/dojo-e2e.yml"]
        Wf_UnitTS[".github/workflows/unit-typescript-sdk.yml"]
        Wf_UnitPY[".github/workflows/unit-python-sdk.yml"]
        Wf_Zizmor[".github/workflows/zizmor.yml"]
    end

    Concept_E2E --> Wf_DojoE2E
    Concept_UnitTS --> Wf_UnitTS
    Concept_UnitPY --> Wf_UnitPY
    Concept_Security --> Wf_Zizmor
```

Sources:  
[.github/workflows/dojo-e2e.yml:1-30](),  
[.github/workflows/unit-python-sdk.yml:1-35](),  
[.github/workflows/unit-typescript-sdk.yml:1-40](),  
[.github/workflows/lint-release-workflows.yml:1-45](),  
[.github/workflows/zizmor.yml:1-35]()  

---

## End-to-End Testing Strategy

The Dojo demo application acts as the primary vehicle for AG-UI's end-to-end testing suite [.github/workflows/dojo-e2e.yml:1-40](). Playwright automates browser interactions against the Next.js frontend while concurrently orchestrating multiple agent backend services.

- **Test Suite Matrix**: Covers 15+ middleware and integration layers (e.g., A2A, Google ADK, LangGraph, Mastra, CrewAI, AWS Strands).
- **Service Health Checking**: Workflows utilize TCP and HTTP probes to guarantee backend services and the frontend are fully responsive before test suites execute.
- **Content Synchronization**: Automated jobs (such as `check-generated-files`) verify that the Dojo content manifest remains synchronized with agent mappings [.github/workflows/dojo-e2e.yml:55-118]().

For detailed configurations, test harness design, and golden trace testing, see [End-to-End Testing Strategy](#9.1).

Sources:  
[.github/workflows/dojo-e2e.yml:1-182]()  

---

## SDK Unit Testing

Unit testing validates protocol correctness, serialization, and client behaviors across each supported language runtime in the polyglot monorepo.

- **TypeScript SDK**: Uses **Vitest** via Nx, enforcing frozen lockfiles and clean build verifications [.github/workflows/unit-typescript-sdk.yml:130-155]().
- **Python SDK**: Managed with **`uv`** and tested via `pytest`, ensuring cross-language fixture conformance and state-streaming compatibility [.github/workflows/unit-python-sdk.yml:128-170]().
- **Community SDKs**: Kotlin, Java, Ruby, and .NET maintain distinct test harnesses integrated into GitHub Actions [.github/workflows/unit-kotlin-sdk.yml](), [.github/workflows/unit-ruby-sdk.yml:1-32](), [.github/workflows/unit-dotnet-sdk.yml]().

For detailed testing patterns per language, see [SDK Unit Testing](#9.2).

Sources:  
[.github/workflows/unit-typescript-sdk.yml:1-155](),  
[.github/workflows/unit-python-sdk.yml:1-170](),  
[.github/workflows/unit-ruby-sdk.yml:1-32]()  

---

## Service Orchestration and Mock Infrastructure

Multi-service agent testing requires reliable orchestration and mock infrastructure to simulate language models without incurring external API costs or non-deterministic failures.

- **Orchestration Scripts**: `run-dojo-everything.js` coordinates concurrent startup of the Dojo frontend and various agent backend services.
- **Mock Servers**: LLMock and AIMock servers provide predictable, stubbed responses for agent actions and tool calls.
- **Startup Sequencing**: Ensures dependencies start in the correct topological order prior to health probe execution.

For details on mock servers and startup sequences, see [Service Orchestration and Mock Infrastructure](#9.3).

Sources:  
[apps/dojo/run-dojo-everything.js](),  
[.github/workflows/dojo-e2e.yml:130-190]()  

---

## CI/CD Workflows

The AG-UI repository enforces automated validation, security gating, and release publishing via GitHub Actions workflows.

- **Path Filtering & Caching**: Workflows scope runs to modified directories and use caching (`actions/cache`) to minimize setup overhead [.github/workflows/unit-typescript-sdk.yml:131-138]().
- **Security Scanning**: `zizmor` analyzes GitHub Actions workflows for security anti-patterns and uploads SARIF reports to GitHub Security Scanning [.github/workflows/zizmor.yml:43-76]().
- **Workflow Linting**: `actionlint` and `shellcheck` protect CI configs and shell scripts from regression [.github/workflows/lint-release-workflows.yml:85-145]().

The diagram below maps workflow automation tasks to their respective code definitions:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Concept_Publish["Release Publishing"]
        Concept_Lint["Workflow Linting"]
        Concept_Prepare["Release PR Preparation"]
        Concept_Preview["Python Preview Publishing"]
    end

    subgraph "Code_Entity_Space"
        Wf_Publish[".github/workflows/publish-release.yml"]
        Wf_Lint[".github/workflows/lint-release-workflows.yml"]
        Wf_Prepare[".github/workflows/prepare-release.yml"]
        Wf_Preview[".github/workflows/publish-python-preview.yml"]
    end

    Concept_Publish --> Wf_Publish
    Concept_Lint --> Wf_Lint
    Concept_Prepare --> Wf_Prepare
    Concept_Preview --> Wf_Preview
```

For complete workflow architectures, see [CI/CD Workflows](#9.4), and for release automation pipelines, see [Release Automation and Publishing Pipelines](#9.5).

Sources:  
[.github/workflows/publish-release.yml:1-55](),  
[.github/workflows/prepare-release.yml:1-110](),  
[.github/workflows/lint-release-workflows.yml:1-145](),  
[.github/workflows/publish-python-preview.yml:1-40]()  

---

For full technical details, consult the child pages:
- [End-to-End Testing Strategy](#9.1)
- [SDK Unit Testing](#9.2)
- [Service Orchestration and Mock Infrastructure](#9.3)
- [CI/CD Workflows](#9.4)
- [Release Automation and Publishing Pipelines](#9.5)

---

