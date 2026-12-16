<!-- source: DeepWiki mcp.deepwiki.com · repo ALwrity/ALwrity · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/README.md](.github/README.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/SUPPORT.md](.github/SUPPORT.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [backend/alwrity_utils/dependency_manager.py](backend/alwrity_utils/dependency_manager.py)
- [backend/alwrity_utils/production_optimizer.py](backend/alwrity_utils/production_optimizer.py)
- [backend/alwrity_utils/router_manager.py](backend/alwrity_utils/router_manager.py)
- [backend/app.py](backend/app.py)
- [backend/main.py](backend/main.py)
- [backend/start_alwrity_backend.py](backend/start_alwrity_backend.py)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/shared/FeatureRoute.tsx](frontend/src/components/shared/FeatureRoute.tsx)
- [frontend/src/components/shared/ProtectedRoute.tsx](frontend/src/components/shared/ProtectedRoute.tsx)
- [frontend/src/utils/demoMode.ts](frontend/src/utils/demoMode.ts)

</details>



### Purpose & Scope
ALwrity is an AI-powered digital-marketing content OS designed to ingest brand context, competitor data, and channel specifics to drive multi-surface content creation (blogs, stories, podcasts, videos, and campaigns) [.github/README.md:11-12](). This page provides a high-level overview of the ALwrity monorepo structure, core architectural concepts, and navigation links to child pages.

For installation and local deployment, see [Getting Started & Local Setup](#1.1). For documentation structures and contribution guidelines, see [Documentation Site & Contributor Workflow](#1.2).

Sources: [.github/README.md:11-32]()

---

### Monorepo Layout & Core Stack

The ALwrity repository is organized as a monorepo containing a FastAPI backend, a React TypeScript frontend, and an MkDocs documentation site [.github/README.md:103-112]().

```mermaid
graph TD
    sub5["Root Directory"]
    sub5 -->|"Backend Services"| BE["backend/"]
    sub5 -->|"Frontend Application"| FE["frontend/"]
    sub5 -->|"Documentation"| DS["docs-site/"]

    BE -->|"Application Bootstrap"| App["backend/app.py"]
    BE -->|"Startup Script"| Start["backend/start_alwrity_backend.py"]
    BE -->|"Router Registry"| RM["backend/alwrity_utils/router_manager.py"]

    FE -->|"Root Router & Shell"| MainFE["frontend/src/App.tsx"]
    FE -->|"Feature Flags & Gating"| DM["frontend/src/utils/demoMode.ts"]
    FE -->|"Access Control"| PR["frontend/src/components/shared/ProtectedRoute.tsx"]
```
*Diagram 1: High-level monorepo layout bridging system domains to code entrypoints.*

Sources: [.github/README.md:103-112](), [backend/app.py:1-60](), [backend/start_alwrity_backend.py:1-35](), [backend/alwrity_utils/router_manager.py:1-15](), [frontend/src/App.tsx:1-25](), [frontend/src/utils/demoMode.ts:1-20]()

---

### Key Architectural Concepts

ALwrity relies on several foundational design patterns to manage multi-tenant environments, feature gating, and dynamic router loading:

- **Feature Flagging & Lean Mode**: The backend evaluates `ALWRITY_ENABLED_FEATURES` inside `backend/app.py` [backend/app.py:38-56]() and `backend/start_alwrity_backend.py` [backend/start_alwrity_backend.py:36-50]() to determine whether to run in `all` mode or a resource-saving feature-only mode. The frontend mirrors this using `getEnabledFeatures()` in `frontend/src/utils/demoMode.ts` [frontend/src/utils/demoMode.ts:53-86]().
- **Dynamic Router Management**: FastAPI routes are conditionally mounted via `RouterManager` using core and optional registries defined in `backend/alwrity_utils/router_manager.py` [backend/alwrity_utils/router_manager.py:15-54]().
- **Authentication & Navigation Guards**: User sessions are protected via Clerk integration (`@clerk/clerk-react`) and enforced through `ProtectedRoute` in `frontend/src/components/shared/ProtectedRoute.tsx` [frontend/src/components/shared/ProtectedRoute.tsx:14-48]().

```mermaid
graph LR
    Env["ALWRITY_ENABLED_FEATURES"] -->|Checked by| AppPy["backend/app.py"]
    AppPy -->|"_is_full_mode()"| RM["backend/alwrity_utils/router_manager.py"]
    RM -->|Mounts| FastAPIApp["FastAPI app instance"]

    ClientEnv["REACT_APP_ENABLED_FEATURES"] -->|Parsed by| Demo["frontend/src/utils/demoMode.ts"]
    Demo -->|Gated by| Guard["frontend/src/components/shared/ProtectedRoute.tsx"]
    Guard -->|Renders| ReactShell["frontend/src/App.tsx"]
```
*Diagram 2: Runtime feature gating and component routing flow across backend and frontend.*

Sources: [backend/app.py:38-56](), [backend/start_alwrity_backend.py:36-50](), [backend/alwrity_utils/router_manager.py:15-74](), [frontend/src/utils/demoMode.ts:53-121](), [frontend/src/components/shared/ProtectedRoute.tsx:14-48]()

---

### Child Pages

For granular technical documentation, environment setup, and operational guides, proceed to the following child sections:

- **1.1. Getting Started & Local Setup** — Covers backend and frontend installation steps, environment variable templates (`backend/env_template.txt`), API key configuration, and executing `start_alwrity_backend.py` alongside `npm start`.
- **1.2. Documentation Site & Contributor Workflow** — Details the MkDocs structure under `docs-site/`, design documentation notes, GitHub action workflows, issue/PR templates, and code contribution standards.

Sources: [.github/README.md:70-92](), [.github/CONTRIBUTING.md:24-82]()

---

