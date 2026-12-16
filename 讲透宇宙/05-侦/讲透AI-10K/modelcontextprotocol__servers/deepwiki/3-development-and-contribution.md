<!-- source: DeepWiki mcp.deepwiki.com · repo modelcontextprotocol/servers · page 3 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [ADDITIONAL.md](ADDITIONAL.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [src/filesystem/__tests__/directory-tree.test.ts](src/filesystem/__tests__/directory-tree.test.ts)
- [src/filesystem/__tests__/roots-utils.test.ts](src/filesystem/__tests__/roots-utils.test.ts)
- [src/filesystem/roots-utils.ts](src/filesystem/roots-utils.ts)

</details>



This document provides an overview of the development practices and contribution workflows for the MCP servers repository. It covers the strategic contribution policy, automated build and release pipeline, and quality standards for maintaining reference implementations.

For detailed contribution guidelines and acceptance criteria, see [Contribution Guidelines and Review Process](#3.1). For documentation of the build toolchains, see [Build Systems (TypeScript and Python)](#3.2). For details on the CI/CD workflows, see [Build and Release Pipeline](#3.3). For testing requirements and quality assurance practices, see [Testing and Quality Assurance](#3.4).

## Purpose and Scope

The MCP servers repository maintains a small, curated set of **reference implementations** that demonstrate the Model Context Protocol. As stated in [README.md:8-9](), these servers are "intended as **reference implementations** to demonstrate MCP features and SDK usage. They are meant to serve as educational examples for developers building their own MCP servers, not as production-ready solutions."

The development process is designed to:

- Maintain high-quality, maintainable reference servers.
- Prioritize demonstrations of underutilized MCP protocol features (Resources, Prompts, Roots).
- Automate versioning, testing, and publishing workflows via [.github/workflows/release.yml]().
- Redirect new server implementations to the broader ecosystem.

**This is not a general-purpose server collection.** The repository explicitly states at [README.md:5-6](): "The repository served by this README is dedicated to housing just the small number of reference servers maintained by the MCP steering group."

New server implementations must be published to the [MCP Registry](https://registry.modelcontextprotocol.io/) instead, following the [quickstart guide](https://github.com/modelcontextprotocol/registry/blob/main/docs/modelcontextprotocol-io/quickstart.mdx).

**Sources**: [README.md:1-9](), [CONTRIBUTING.md:1-24]()

## Contribution Policy

### Contribution Types and Acceptance Criteria

**What We Accept**
The repository accepts three types of contributions per [CONTRIBUTING.md:15-18]():
1. **Bug fixes** — "Help us squash those pesky bugs."
2. **Usability improvements** — "Making servers easier to use for humans and agents."
3. **Enhancements that demonstrate MCP protocol features** — Contributions that "help reference servers better illustrate underutilized aspects of the MCP protocol beyond just Tools, such as Resources, Prompts, or Roots."

**What We're Selective About**
Per [CONTRIBUTING.md:20-21](), the repository is "more selective about" other new features, especially if they're "not crucial to the server's core purpose or are highly opinionated."

**What We Don't Accept**
The repository explicitly rejects two contribution types:
1. **New server implementations** — Per [CONTRIBUTING.md:23-24](), these should be published to the MCP Server Registry instead.
2. **Server listings in README** — Per [CONTRIBUTING.md:8-9](), the repository is "**no longer accepting PRs** to add server links to the README."

### Contribution Decision Flow

```mermaid
graph TD
    START["Contribution<br/>Submitted"]
    
    TYPE{"Type?"}
    
    START --> TYPE
    
    TYPE -->|"New Server"| REJECT_SERVER["Rejected<br/>CONTRIBUTING.md:23-24"]
    TYPE -->|"README Listing"| REJECT_LISTING["Rejected<br/>CONTRIBUTING.md:8-9"]
    TYPE -->|"Enhancement"| CATEGORY
    
    REJECT_SERVER --> REGISTRY["Redirect to<br/>MCP Registry"]
    REJECT_LISTING --> REGISTRY
    
    CATEGORY{"Category?"}
    
    CATEGORY -->|"Bug Fix"| ACCEPTED["Likely Accepted<br/>CONTRIBUTING.md:16"]
    CATEGORY -->|"Usability"| ACCEPTED["Likely Accepted<br/>CONTRIBUTING.md:17"]
    CATEGORY -->|"MCP Protocol Feature"| ACCEPTED["Likely Accepted<br/>CONTRIBUTING.md:18"]
    CATEGORY -->|"Other Feature"| SELECTIVE["Selective Review<br/>CONTRIBUTING.md:20-21"]
    
    ACCEPTED --> PR_TEMPLATE["Use PR Template<br/>.github/pull_request_template.md"]
    SELECTIVE --> PR_TEMPLATE
    
    PR_TEMPLATE --> CHECKLIST["Satisfy Checklist:<br/>• Protocol knowledge<br/>• Security practices<br/>• README updates<br/>• LLM testing<br/>• Error handling"]
    
    CHECKLIST --> LANG{"Language?"}
    
    LANG -->|"TypeScript"| TS_TEST["vitest tests<br/>CONTRIBUTING.md:28"]
    LANG -->|"Python"| PY_TEST["pytest tests"]
    
    TS_TEST --> REVIEW["PR Review"]
    PY_TEST --> REVIEW
    
    REVIEW --> MERGE["Merge to main"]
    MERGE --> CI_RUN["CI Validation<br/>.github/workflows/typescript.yml<br/>.github/workflows/python.yml"]
```

**Sources**: [CONTRIBUTING.md:1-40](), [.github/pull_request_template.md:1-44](), [README.md:1-9]()

## Development Workflow

### Pull Request Template
The repository provides a comprehensive pull request template at [.github/pull_request_template.md]() that guides contributors through the submission process, requiring details on motivation, testing, and potential breaking changes [.github/pull_request_template.md:16-23]().

### Testing Framework Requirements
Per [CONTRIBUTING.md:27-28](), "When adding or configuring tests for servers implemented in TypeScript, use **vitest** as the test framework."

**TypeScript Servers**:
- Framework: `vitest` [CONTRIBUTING.md:28]()
- Build: `npm run build` [.github/workflows/typescript.yml:71]()
- Install: `npm ci` [.github/workflows/typescript.yml:67]()

**Python Servers**:
- Package manager: `uv` [.github/workflows/python.yml:39]()
- Type checking: `pyright` [.github/workflows/python.yml:89]()
- Testing: `pytest` [.github/workflows/python.yml:63]()

### Local Validation Flow

```mermaid
graph TB
    DEV["Developer<br/>Makes Changes"]
    
    DEV --> LANG{"Language?"}
    
    LANG -->|"TypeScript"| TS_VALIDATE["Local Validation"]
    LANG -->|"Python"| PY_VALIDATE["Local Validation"]
    
    TS_VALIDATE --> TS_INSTALL["npm ci"]
    TS_INSTALL --> TS_BUILD["npm run build"]
    TS_BUILD --> TS_TEST["npm test (vitest)"]
    
    PY_VALIDATE --> PY_SYNC["uv sync --frozen"]
    PY_SYNC --> PY_TYPE["uv run pyright"]
    PY_TYPE --> PY_TEST["uv run pytest"]
    
    TS_TEST --> CHECK_PASS{"All Pass?"}
    PY_TEST --> CHECK_PASS
    
    CHECK_PASS -->|"Yes"| SUBMIT_PR["Submit PR"]
    CHECK_PASS -->|"No"| FIX["Fix Issues"]
    FIX --> DEV
```

**Sources**: [CONTRIBUTING.md:26-28](), [.github/pull_request_template.md:32-41](), [.github/workflows/typescript.yml:42-48](), [.github/workflows/python.yml:46-63]()

## Build and Release Automation

The repository uses an automated release system with date-based versioning (CalVer) triggered manually by maintainers via `workflow_dispatch` [RELEASING.md:7-17]().

### Release Pipeline Architecture

```mermaid
graph TB
    TRIGGER["workflow_dispatch<br/>release.yml"]
    
    subgraph "Metadata & Detection"
        GEN_VERSION["scripts/release.py<br/>generate-version"]
        DETECT_PKG["scripts/release.py<br/>find_changed_packages"]
    end
    
    subgraph "Verification & Publishing"
        GUARD["Double-Publish Guard<br/>(Check Registry)"]
        RUN_TESTS["npm test / uv run pytest"]
        PUBLISH["Trusted Publishing<br/>(OIDC)"]
    end
    
    TRIGGER --> GEN_VERSION
    GEN_VERSION --> DETECT_PKG
    DETECT_PKG --> GUARD
    GUARD --> RUN_TESTS
    RUN_TESTS --> PUBLISH
    
    PUBLISH -->|"npm"| NPM_REG["@modelcontextprotocol/*"]
    PUBLISH -->|"PyPI"| PYPI_REG["mcp-server-*"]
```

### Release Process Details
- **Trusted Publishing**: Authentication uses OIDC trusted publishing on both npm and PyPI; no registry tokens are stored [RELEASING.md:9-12]().
- **Versioning**: Uses Calendar Versioning (CalVer) generated by `gen_version()` (e.g., `2026.7.4`) [scripts/release.py:124-127]().
- **Change Detection**: A package is considered changed if any `.py`, `.ts`, or `.md` file in its directory has been modified since the last release tag [RELEASING.md:16](), [scripts/release.py:118-119]().
- **Failures**: Failed matrix jobs can be re-run individually using `gh run rerun <run-id> --failed` [RELEASING.md:27-29]().
- **Automation Script**: The `scripts/release.py` script handles version generation, matrix creation, and package updates for both `NpmPackage` and `PyPiPackage` types [scripts/release.py:63-102]().

**Sources**: [RELEASING.md:1-49](), [.github/workflows/release.yml](), [scripts/release.py:1-215]()

## Quality Standards and Security

### Security Model
The servers are reference implementations and not production-ready solutions [SECURITY.md:7-9](). Security vulnerabilities in the SDKs should be reported through the GitHub Security Advisory process in the relevant SDK repository [SECURITY.md:14-18]().

### PR Checklist Requirements
All contributions must satisfy the checklist in [.github/pull_request_template.md:32-41](), including:
- Adherence to MCP security best practices.
- Updated server READMEs.
- Successful testing with an LLM client.
- Documented environment variables and configuration options.

**Sources**: [SECURITY.md:1-21](), [.github/pull_request_template.md:32-41]()

---
For details on specific topics, see the following child pages:
- [Contribution Guidelines and Review Process](#3.1)
- [Build Systems (TypeScript and Python)](#3.2)
- [Build and Release Pipeline](#3.3)
- [Testing and Quality Assurance](#3.4)

---

