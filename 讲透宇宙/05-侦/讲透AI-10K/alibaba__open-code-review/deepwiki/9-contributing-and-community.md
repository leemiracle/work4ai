<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · page 9 Contributing and Community · fetched 2026-11-19 -->

# Contributing and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/i18n/CONTRIBUTING.ja-JP.md](docs/i18n/CONTRIBUTING.ja-JP.md)
- [docs/i18n/CONTRIBUTING.ko-KR.md](docs/i18n/CONTRIBUTING.ko-KR.md)
- [docs/i18n/CONTRIBUTING.ru-RU.md](docs/i18n/CONTRIBUTING.ru-RU.md)
- [docs/i18n/CONTRIBUTING.zh-CN.md](docs/i18n/CONTRIBUTING.zh-CN.md)
- [pages/src/content/docs/en/contributing.md](pages/src/content/docs/en/contributing.md)
- [pages/src/content/docs/ja/contributing.md](pages/src/content/docs/ja/contributing.md)
- [pages/src/content/docs/ko/contributing.md](pages/src/content/docs/ko/contributing.md)
- [pages/src/content/docs/ru/contributing.md](pages/src/content/docs/ru/contributing.md)
- [pages/src/content/docs/zh/contributing.md](pages/src/content/docs/zh/contributing.md)

</details>



Open Code Review (`ocr`) is an open-source project hosted by Alibaba, developed under the **Apache License 2.0** [CONTRIBUTING.md:1-5](). We welcome community contributions across bug reports, feature suggestions, documentation enhancements, and direct code changes [CONTRIBUTING.md:11-20]().

This page provides a high-level overview of community guidelines, development standards, the pull request lifecycle, and project governance. For granular technical instructions regarding environment setup, workflow helpers, and security protocols, refer to the child pages.

Sources: [CONTRIBUTING.md:1-20]()

## Community Guidelines

By participating in this project, all contributors agree to maintain a respectful, inclusive, and constructive environment [CONTRIBUTING.md:7-10](). 

### Communication Channels

- **Bug Reports**: Use GitHub Issues with reproduction steps and version info (`ocr version`) to report failures [CONTRIBUTING.md:15-15]().
- **Feature Ideas**: Start a discussion in GitHub Discussions or open a Feature Request issue [CONTRIBUTING.md:16-16]().
- **Documentation**: Improve explanations, fix typos, or add examples [CONTRIBUTING.md:17-17]().
- **Pull Requests**: Review code from other contributors to help reduce maintainer load [CONTRIBUTING.md:18-18]().
- **Security Disclosures**: Report vulnerabilities securely following the guidelines detailed in child page **[Security Policy and Governance](#9.2)**.

Sources: [CONTRIBUTING.md:7-19]()

---

## Development Setup and Workflow

Contributing code requires **Go 1.26.10+**, **Git**, and **GNU Make** [CONTRIBUTING.md:23-28](). The repository is organized modularly with the CLI entrypoint in `cmd/opencodereview/` and core packages under `internal/` [CONTRIBUTING.md:141-165]().

### Quick Start

```bash
# 1. Fork and clone the repository
git clone https://github.com/<your-username>/open-code-review.git
cd open-code-review

# 2. Add upstream remote to sync updates
git remote add upstream https://github.com/alibaba/open-code-review.git

# 3. Build the program
make build

# 4. Run tests with race detection
make test
```

Contributors must execute checks prior to commits, which automatically formats code, validates static analysis, and verifies SPDX license headers [CONTRIBUTING.md:111-134](). AI-assisted coding is permitted provided contributors disclose usage, thoroughly review all generated content, and understand every line [CONTRIBUTING.md:173-179]().

### Contribution Impact Mapping: Natural Language to Code Entities

Title: Contribution Impact Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AddNewLLMProvider"]
        B["FixReviewLogic"]
        C["UpdateWebUI"]
        D["AddBuiltinTool"]
        E["UpdateCLIConfigTUI"]
    end

    subgraph "CodeEntitySpace"
        A --> LLM["internal/llm/"]
        B --> AGENT["internal/agent/"]
        C --> VIEWER["internal/viewer/ & pages/"]
        D --> TOOL["internal/tool/"]
        E --> CONFIG["internal/config/"]
    end

    subgraph "ExecutionEntrypoints"
        LLM --> CLI["cmd/opencodereview/"]
        AGENT --> CLI
        VIEWER --> CLI
        TOOL --> CLI
        CONFIG --> CLI
    end
```

Sources: [CONTRIBUTING.md:23-48](), [CONTRIBUTING.md:111-171]()

For comprehensive details on prerequisites, build options, test coverage thresholds, and workflow helpers, see **[Development Setup and Workflow](#9.1)**.

---

## Pull Request Process and Contribution Standards

OCR uses a fork-and-pull request workflow. Submissions must adhere to strict code standards:

- **Branching**: Create feature branches from `main` using standard prefixes (`feat/`, `fix/`, `docs/`, `refactor/`, `test/`, `chore/`) [CONTRIBUTING.md:64-84]().
- **Commit Messages**: Follow [Conventional Commits](https://www.conventionalcommits.org/) format (`<type>(<scope>): <summary>`) [CONTRIBUTING.md:85-101]().
- **License Headers**: Every source file must contain an SPDX license header; run `make license-add` to insert them automatically [CONTRIBUTING.md:111-119]().
- **Code Quality**: Verify code with `make check`, `make test`, and `make build` before submitting [CONTRIBUTING.md:121-134]().

### AI-Assisted Development Rules

When utilizing AI/LLM tools:
1. Disclose tool and model usage in the initial issue or pull request description [CONTRIBUTING.md:173-179]().
2. Maintain complete comprehension of every line of code submitted [CONTRIBUTING.md:173-179]().
3. Answer reviewer questions based on your own understanding rather than AI-generated replies [CONTRIBUTING.md:173-179]().
4. Avoid iterative commit cycles (`AI generated -> fixed -> fixed`) without proper human code review [CONTRIBUTING.md:173-179]().
5. Do not attribute commits to AI via "Assisted-by" or similar trailers [CONTRIBUTING.md:173-179]().

Sources: [CONTRIBUTING.md:62-179]()

---

## Governance and Project Values

Technical governance relies on collaborative, transparent discussions via GitHub issues and pull requests. Maintainers oversee repository access, review PRs, and drive official releases. The project values open development, compatibility awareness, security first, component ownership with cross-project accountability, and documentation/implementation alignment [CONTRIBUTING.md:11-20]().

### Architectural Governance Mapping: Natural Language to Code Entities

Title: Architectural Governance Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G1["AddSecurityCheckRule"]
        G2["ConfigureTelemetryExporter"]
        G3["ManageReviewSessionPersistence"]
    end

    subgraph "CodeEntitySpace"
        G1 --> RULES["internal/config/rules/"]
        G2 --> TELEM["internal/telemetry/"]
        G3 --> SESS["internal/session/"]
    end

    subgraph "ExecutionEntrypoints"
        RULES --> MAIN["cmd/opencodereview/"]
        TELEM --> MAIN
        SESS --> MAIN
    end
```

Sources: [CONTRIBUTING.md:136-165]()

---

## Security Policy

Security is a fundamental design requirement, enforcing hard boundaries between untrusted inputs and secure subsystems. The project prioritizes security, and changes affecting credentials, API keys, or execution safety require extra scrutiny [CONTRIBUTING.md:7-10]().

For full details on security disclosure policies (`SECURITY.md`), code of conduct, governance structures, assurance cases, and issue templates, see **[Security Policy and Governance](#9.2)**.

Sources: [CONTRIBUTING.md:1-10]()

---

## Project Roadmap

The OCR roadmap tracks planned architectural improvements, feature expansions, and ecosystem integrations managed publicly through community issues and project milestones. Significant changes (new features, architectural changes, breaking changes) should be proposed via a GitHub Issue before implementation to allow community discussion [CONTRIBUTING.md:11-20]().

Sources: [CONTRIBUTING.md:11-20]()

---

## Child Pages

- **[Development Setup and Workflow](#9.1)** — Prerequisites, source compilation, race detection, coverage requirements, `.claude/commands` helpers, and development conventions.
- **[Security Policy and Governance](#9.2)** — Vulnerability reporting (`SECURITY.md`), code of conduct, governance model, assurance cases, and issue templates.

---

_End of Contributing and Community page._

---

