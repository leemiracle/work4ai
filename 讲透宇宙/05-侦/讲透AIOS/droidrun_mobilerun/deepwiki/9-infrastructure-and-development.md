<!-- source: DeepWiki mcp.deepwiki.com · repo droidrun/mobilerun · page 9 Infrastructure and Development · fetched 2026-11-16 -->

# Infrastructure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bounty.yml](.github/workflows/bounty.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [static/mobilerun-dark.png](static/mobilerun-dark.png)
- [static/mobilerun.png](static/mobilerun.png)

</details>



This section provides an overview of the technical foundations supporting the `mobilerun` ecosystem. It covers the automation pipelines that manage releases, the containerization strategy for portable deployment, the testing frameworks ensuring system reliability, and the guidelines for community contributions.

## CI/CD and Release Pipeline

The `mobilerun` project utilizes GitHub Actions to automate the software development lifecycle, ensuring high code quality and seamless distribution. The pipeline manages complex tasks such as version synchronization between the core `mobilerun` package and the `droidrun` compatibility shim.

Key workflows include:
*   **PyPI Publishing**: Automated publishing to PyPI and TestPyPI using OpenID Connect (OIDC) for secure, passwordless authentication.
*   **Version Integrity**: Strict checks to ensure the `pyproject.toml` version matches the git tag and that the compatibility shim is correctly pinned to the core version.
*   **Security Scanning**: Integrated static analysis using `bandit` to identify security vulnerabilities and `safety` to scan for known issues in dependencies.
*   **Community Management**: Automated syncing of GitHub Issue labels (e.g., `eligible`, `bounty-official`, `claimed`) with the project's internal bounty board.

For details, see [CI/CD and Release Pipeline](#9.1).

### Release and Security Flow
The following diagram illustrates how code moves from local development through security gates to public distribution.

**Release Pipeline Logic**
```mermaid
graph TD
    subgraph "Development Space"
        A["Developer Code"] -- "bandit -r mobilerun" --> B["Security Scan"]
        B -- "safety scan" --> C["Dependency Check"]
    end

    subgraph "GitHub Actions Space"
        C -- "git push --tags" --> D["version-check job"]
        D -- "Check pyproject.toml" --> E["build job"]
        E -- "Build mobilerun & droidrun" --> F["publish-to-testpypi"]
        F -- "OIDC Auth" --> G["publish-to-pypi"]
    end

    subgraph "Registry Space"
        G --> H["PyPI: mobilerun"]
        G --> I["PyPI: droidrun (shim)"]
    end
```
Sources: [README.md:117-134](), [.github/workflows/publish.yml:1-30](), [.github/workflows/publish.yml:31-62](), [.github/workflows/bounty.yml:60-73]()

## Docker Deployment

To simplify environment setup and ensure cross-platform consistency, `mobilerun` provides official Docker support. The containerized environment bundles essential system dependencies, such as `android-tools-adb`, which are required for physical device communication.

The `Dockerfile` is optimized for size using a `python:3.12-slim` base and utilizes `uv` for high-performance dependency management. It supports all major LLM provider groups (OpenAI, Anthropic, Gemini, etc.) out of the box.

For details, see [Docker Deployment](#9.2).

### Docker Infrastructure
This diagram maps the Docker configuration to the resulting container environment.

**Containerization Mapping**
```mermaid
graph LR
    subgraph "Dockerfile Definitions"
        DF["Dockerfile"] --> BASE["python:3.12-slim"]
        DF --> PKG["apt-get install android-tools-adb"]
        DF --> UV["uv pip install .[all]"]
    end

    subgraph "Runtime Environment"
        ENTRY["ENTRYPOINT"] --> CLI["/home/mobilerun/.local/bin/mobilerun"]
        VOL["Volumes"] --> ADB["/dev/bus/usb (Host ADB)"]
    end
```
Sources: [Dockerfile:1-10](), [Dockerfile:16-25]()

## Testing

The testing infrastructure is designed to validate the interaction between LLM agents and mobile hardware. Tests cover critical paths including coordinate transformation logic, XML parsing for the `FastAgent`, and the reliability of the `VisualRemoteDriver`.

Key test areas include:
*   **Coordinate Transformation**: Ensuring native device coordinates map correctly to the model's visual field.
*   **Tool Registry**: Verifying that tools are correctly filtered based on device capabilities (e.g., vision-only vs. accessibility-enabled).
*   **Parser Integrity**: Validating that the `FastAgent` correctly interprets XML-based tool calls from LLMs.

For details, see [Testing](#9.3).

Sources: [README.md:103-107]()

## Contributing

`mobilerun` is an open-source project that encourages community participation. The contribution workflow is designed to maintain high standards for code readability and security.

Guidelines include:
*   **Environment Setup**: Standardized use of virtual environments and the `[dev]` dependency group.
*   **Coding Standards**: Mandatory type hinting for all Python functions and adherence to PEP 8.
*   **Skill Documentation**: New agent capabilities should be documented using the `SKILL.md` format to help the LLM understand available actions.

For details, see [Contributing](#9.4).

Sources: [CONTRIBUTING.md:15-26](), [CONTRIBUTING.md:28-40]()

---

