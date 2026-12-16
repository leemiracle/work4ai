<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 12 Infrastructure, CI/CD, and Compliance · fetched 2026-11-12 -->

# Infrastructure, CI/CD, and Compliance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .github/workflows/dependency-review.yml
- .github/workflows/release-images.yml
- SECURITY.md
- frontend/src/features/canvas/domain/lastVideoModel.ts
- frontend/src/features/canvas/domain/nodeRegistry.ts
- frontend/src/features/canvas/ui/ProviderModelPicker.tsx
- sbom.spdx.json
- scripts/check_dependency_licenses.py
- tests/test_dependency_license_gate.py

</details>



This section provides an overview of the DramaClaw infrastructure, including its containerization strategy, automated delivery pipelines, and rigorous compliance framework. The project emphasizes "Port Closure" and "Dependency Hygiene" to ensure that the Community Edition (CE) remains a self-contained, secure, and legally compliant environment for local AI-driven video production.

### System Infrastructure Overview

DramaClaw is distributed primarily as a multi-container Docker application. The architecture separates the Python-based backend service from the React-based frontend, orchestrated via Nginx and Docker Compose.

*   **Backend Image:** A unified Python environment managed by `uv`, containing the FastAPI application, task runners, and AI agent logic [pyproject.toml:1-50]().
*   **Frontend Image:** A static build of the React SPA served via Nginx, with environment-aware routing [frontend/Dockerfile:1-30]().
*   **Sandbox Security:** Critical binaries used by the Codex Bridge are wrapped in sandboxed environments to prevent arbitrary code execution during document parsing or asset processing.

For a deep dive into container layouts and volume management, see **[Docker and Deployment](#12.1)**.

---

### CI/CD and Compliance Framework

The project utilizes GitHub Actions for continuous integration, focusing on three pillars: functional correctness, dependency security, and license compliance.

#### Automated Workflows
The CI pipeline (`ci.yml`) enforces a "Port Closure" rule, ensuring that in `ST_EDITION=ce` mode, all system ports are satisfied by local adapters rather than external enterprise services [.github/workflows/ci.yml:28-31]().

| Workflow | Purpose | Key Tools |
| :--- | :--- | :--- |
| `ci.yml` | Linting, Port Closure check, and Pytest suite [.github/workflows/ci.yml:1-40]() | `uv`, `ruff`, `pytest` |
| `release-images.yml` | Multi-arch (amd64/arm64) Docker builds [.github/workflows/release-images.yml:47-85]() | `buildx`, `Docker Hub` |
| `dependency-review.yml` | Scans PRs for prohibited licenses [.github/workflows/dependency-review.yml:1-60]() | `dependency-review-action` |

#### License and SBOM Compliance
DramaClaw maintains a "Hard Zero" policy against strong copyleft licenses (e.g., GPL, AGPL) to remain compatible with its Elastic-2.0 distribution [scripts/check_dependency_licenses.py:2-10]().
*   **License Gate:** A custom script `check_dependency_licenses.py` audits the full dependency tree against a whitelist of permissive and weak-copyleft licenses [scripts/check_dependency_licenses.py:66-80]().
*   **SBOM:** Software Bill of Materials are generated in SPDX format, providing a machine-readable inventory of every library included in the distribution [sbom.spdx.json:1-22]().

For details on security policies and compliance artifacts, see **[CI/CD, Compliance, and Security](#12.2)**.

---

### Infrastructure to Code Mapping

The following diagram illustrates how infrastructure definitions in the repository map to the operational entities of the DramaClaw system.

**Infrastructure Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CI["CI/CD Pipeline"]
        COMP["Compliance & Licensing"]
        DEPLOY["Deployment Units"]
    end

    subgraph "Code Entity Space"
        CI_WF[".github/workflows/ci.yml"]
        REL_WF[".github/workflows/release-images.yml"]
        
        LIC_SCR["scripts/check_dependency_licenses.py"]
        SBOM_JSON["sbom.spdx.json"]
        
        DOCKER_API["Dockerfile (Root)"]
        DOCKER_WEB["frontend/Dockerfile"]
        COMPOSE["docker-compose.yml"]
    end

    CI --> CI_WF
    CI --> REL_WF
    COMP --> LIC_SCR
    COMP --> SBOM_JSON
    DEPLOY --> DOCKER_API
    DEPLOY --> DOCKER_WEB
    DEPLOY --> COMPOSE

    style CI_WF stroke-dasharray: 5 5
    style REL_WF stroke-dasharray: 5 5
```
Sources: [.github/workflows/ci.yml:1-5](), [.github/workflows/release-images.yml:1-5](), [scripts/check_dependency_licenses.py:1-23](), [sbom.spdx.json:1-12]().

---

### Testing Strategy

The infrastructure supports a multi-layered testing strategy to ensure stability across releases.
*   **Backend:** Uses `pytest` with `xdist` for parallel execution of unit and contract tests [.github/workflows/ci.yml:37-39]().
*   **Frontend:** Employs Vitest and MSW (Mock Service Worker) to simulate backend API responses without requiring a live server.
*   **License Tests:** Specific tests ensure the license classifier correctly identifies and blocks prohibited dependency types [tests/test_dependency_license_gate.py:14-43]().

For the complete testing hierarchy, see **[Testing Strategy](#12.3)**.

**Testing Flow and Entity Association**
```mermaid
graph LR
    subgraph "Test Suites"
        PY["Pytest (Backend)"]
        VIT["Vitest (Frontend)"]
        LIC_GATE["License Gate"]
    end

    subgraph "Target Entities"
        API_RT["novelvideo.api.routes"]
        CORE_LOGIC["novelvideo.services"]
        FE_COMP["frontend/src/components"]
        UV_LOCK["uv.lock (Dependencies)"]
    end

    PY -- "validates" --> API_RT
    PY -- "validates" --> CORE_LOGIC
    VIT -- "mocks" --> API_RT
    VIT -- "validates" --> FE_COMP
    LIC_GATE -- "audits" --> UV_LOCK
```
Sources: [.github/workflows/ci.yml:37-39](), [tests/test_dependency_license_gate.py:44-52](), [scripts/check_dependency_licenses.py:8-11]().

---

### Security Policy

DramaClaw maintains a proactive security stance. Vulnerabilities are handled through private disclosure channels rather than public issues to protect self-hosted deployments [SECURITY.md:13-24]().

*   **Supported Versions:** Only `main` and the latest tagged releases receive active security patches [SECURITY.md:7-11]().
*   **Reporting:** Private reports are accepted via email or GitHub Security Advisories [SECURITY.md:20-23]().

Sources: [SECURITY.md:1-52]().

---

