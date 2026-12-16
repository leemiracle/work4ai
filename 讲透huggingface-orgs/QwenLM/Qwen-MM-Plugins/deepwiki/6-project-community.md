<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-MM-Plugins · page 6 Project & Community · fetched 2026-11-18 -->

# Project & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



The Qwen-MM-Plugins project is an open-source initiative designed to extend the capabilities of Large Multimodal Models (LMMs) through a modular Model Context Protocol (MCP) framework. This page provides a high-level overview of how the community interacts with the codebase, the standards for contribution, and the policies governing security and licensing.

## Governance and Standards

The project follows a modular contribution model where each capability is isolated to minimize dependency bloat and ensure system stability. Maintainers prioritize backward compatibility for MCP tool signatures to prevent breaking existing agent workflows in harnesses like Claude Code or Qwen Code.

### Key Technical Standards
*   **Capability Isolation**: All capability-specific logic must reside within `src/capabilities/<name>/` [CONTRIBUTING.md:24-25]().
*   **Lazy Loading**: To keep the base installation lightweight, optional heavy dependencies must be imported lazily within tool handlers [CONTRIBUTING.md:28-29]().
*   **Dependency Profiles**: The project uses `uv` for dependency management, supporting `base`, `core`, and `all` profiles to accommodate different hardware and use cases [CONTRIBUTING.md:12-16]().
*   **Code Quality**: The project enforces strict linting and formatting using `ruff` [CONTRIBUTING.md:39-42]().

## Contribution Lifecycle

Contributions are managed through GitHub Issues and Pull Requests. The lifecycle ensures that every change is verified against the supported MCP harnesses and does not leak sensitive information.

### Verification Flow
Contributors are expected to verify their changes locally before submission. This includes running the `pytest` suite and checking system dependencies via the `--check-system` flag available in MCP servers.

| Stage | Action | Code Entity / Tool |
| :--- | :--- | :--- |
| **Development** | Install dev environment | `scripts/dev-install.sh` |
| **Linting** | Format and check code | `ruff format .` / `ruff check .` |
| **Testing** | Execute test suite | `python3 -m pytest tests/` |
| **Submission** | Fill PR Template | `.github/PULL_REQUEST_TEMPLATE.md` |

For a detailed guide on contribution standards, see [Contributing](#6.1).

## Project Structure & Code Mapping

The following diagram bridges the community-facing contribution concepts to the underlying code entities.

### Contribution to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Bug Report"["Bug Report"]
        "Feature PR"["Feature PR"]
        "Security Disclosure"["Security Disclosure"]
    end

    subgraph "Code Entity Space"
        "IssueTemplate"[".github/ISSUE_TEMPLATE/bug_report.yml"]
        "PRTemplate"[".github/PULL_REQUEST_TEMPLATE.md"]
        "SecurityPolicy"["SECURITY.md"]
        "ContribGuide"["CONTRIBUTING.md"]
    end

    "Bug Report" --> "IssueTemplate"
    "Feature PR" --> "PRTemplate"
    "Feature PR" --> "ContribGuide"
    "Security Disclosure" --> "SecurityPolicy"
```
Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-66](), [.github/PULL_REQUEST_TEMPLATE.md:1-14](), [CONTRIBUTING.md:1-56](), [SECURITY.md:1-29]()

## Security and Compliance

The project maintains a strict security policy to protect users' API keys and local data. Vulnerabilities are handled through private disclosure channels rather than public issues.

### Security and Licensing Overview
*   **Security Policy**: Managed via `SECURITY.md`, emphasizing the use of GitHub private vulnerability reporting [SECURITY.md:13-14]().
*   **Licensing**: The core project is licensed under **Apache License 2.0** [LICENSE:2-3]().
*   **Attribution**: Third-party components, such as the Blender and FreeCAD addons, may carry their own licenses (e.g., MIT) as noted in their respective directories.

For details on security reporting and licensing terms, see [Security & Licensing](#6.2).

### Security Reporting Workflow
```mermaid
sequenceDiagram
    participant Reporter as "Contributor/Security Researcher"
    participant GH as "GitHub Private Advisory"
    participant Maintainer as "Project Maintainers"
    participant Repo as "Main Branch / Releases"

    Reporter->>GH: "Submit Vulnerability Report"
    Note over GH: "Reference SECURITY.md for requirements"
    GH->>Maintainer: "Notify Maintainers"
    Maintainer->>Maintainer: "Investigate & Develop Fix"
    Maintainer->>Repo: "Merge Security Patch"
    Maintainer->>Reporter: "Coordinate Disclosure"
```
Sources: [SECURITY.md:9-29](), [CONTRIBUTING.md:53-55]()

## Child Pages

*   **[Contributing](#6.1)**: Deep dive into capability isolation, lazy import patterns, MCP backward compatibility, and the verification lifecycle.
*   **[Security & Licensing](#6.2)**: Detailed security disclosure process, Apache 2.0 terms, and third-party license notices.

---

