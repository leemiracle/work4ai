<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/jadx-ai-mcp · page 7 Community and Contributing · fetched 2026-11-16 -->

# Community and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [docs/contributing.md](docs/contributing.md)

</details>



This page provides high-level guidelines for participating in the JADX-AI-MCP community and contributing to the project. It outlines the expectations for interaction, the technical workflow for contributions, and how to report security vulnerabilities.

## Community Overview

The JADX-AI-MCP project is a collaborative effort to enhance Android reverse engineering through the Model Context Protocol (MCP). We welcome contributions that improve the Java plugin `jadx-ai-mcp` or the Python server `jadx-mcp-server` [CONTRIBUTING.md:1-3]().

```mermaid
graph TD
    subgraph "Natural Language Space (Community)"
        USER["Community Member"]
        COC["Code of Conduct"]
        REP["Issue Reporter"]
    end

    subgraph "Code Entity Space (Project Repositories)"
        PLUGIN["jadx-ai-mcp (Java)"]
        SERVER["jadx-mcp-server (Python)"]
        DOCS["/docs/contributing.md"]
    end

    USER -- "Follows" --> COC
    REP -- "Opens Issue in" --> PLUGIN
    REP -- "Opens Issue in" --> SERVER
    USER -- "Reads Guidelines" --> DOCS
```

Sources: [CONTRIBUTING.md:1-15](), [docs/contributing.md:1-5]()

## Code of Conduct

We as members, contributors, and leaders pledge to make participation in our community a harassment-free experience for everyone [CODE_OF_CONDUCT.md:4-11](). We expect participants to demonstrate empathy, use welcoming language, and accept constructive feedback [CODE_OF_CONDUCT.md:18-27].

**Key Standards:**
*   **Enforcement**: Community leaders are responsible for clarifying and enforcing standards of acceptable behavior [CODE_OF_CONDUCT.md:40-45]().
*   **Consequences**: Actions for violations range from private correction to permanent bans [CODE_OF_CONDUCT.md:75-115]().

For details, see [Code of Conduct](#7.1).

Sources: [CODE_OF_CONDUCT.md:1-135]()

## How to Contribute

We welcome contributions that improve functionality, performance, or documentation [CONTRIBUTING.md:3](). The development process requires specific environments for each component:
*   **Java Plugin**: Requires JDK 11+ and Gradle [docs/contributing.md:8-10]().
*   **Python Server**: Requires Python 3.10+ and the `uv` package manager [docs/contributing.md:9-33]().

### Contribution Workflow

1.  **Fork and Clone**: Fork the target repository and create a feature branch [CONTRIBUTING.md:7-17]().
2.  **Development**: Follow coding styles (Google Java Style for the plugin, PEP 8/Black for the server) [docs/contributing.md:60-72]().
3.  **Testing**: Run `./gradlew test` for Java changes and `pytest tests/` for Python changes [docs/contributing.md:44-51]().
4.  **Submission**: Submit a Pull Request with atomic, meaningful commits [CONTRIBUTING.md:40-58]().

```mermaid
graph LR
    subgraph "Contribution Process"
        FORK["Fork/Clone"]
        DEV["Coding & Style"]
        TEST["Testing (Gradle/Pytest)"]
        PR["Pull Request"]
    end

    subgraph "Code Standards"
        JSTYLE["Google Java Style"]
        PSTYLE["PEP 8 / Black"]
    end

    FORK --> DEV
    DEV --> JSTYLE
    DEV --> PSTYLE
    JSTYLE --> TEST
    PSTYLE --> TEST
    TEST --> PR
```

For details, see [How to Contribute](#7.2).

Sources: [CONTRIBUTING.md:5-70](), [docs/contributing.md:1-72]()

## Security Policy

Security is a priority for the JADX-AI-MCP project. We request that vulnerabilities be reported responsibly through GitHub Security Advisories rather than public issues [SECURITY.md:3-6]().

*   **Reporting**: Open a new security advisory at `https://github.com/zinja-coder/jadx-ai/security/advisories` [SECURITY.md:5]().
*   **Response**: Maintainers aim to respond within 3 working days [SECURITY.md:6]().
*   **Mitigation**: Confirmed vulnerabilities will be addressed in the next release [SECURITY.md:7]().

Sources: [SECURITY.md:1-7]()

## Communication

For large features or significant architectural changes, please open an issue first to discuss the proposal with the maintainers [CONTRIBUTING.md:78-80](). This ensures alignment with the project roadmap before significant effort is invested.

Sources: [CONTRIBUTING.md:78-82]()

---

