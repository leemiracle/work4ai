# Page: Overview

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

# Page: Getting Started & Local Setup

# Getting Started & Local Setup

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
- [backend/api/wix_routes.py](backend/api/wix_routes.py)
- [backend/env_template.txt](backend/env_template.txt)
- [backend/routers/gsc_auth.py](backend/routers/gsc_auth.py)
- [backend/routers/wordpress_oauth.py](backend/routers/wordpress_oauth.py)
- [backend/services/analytics/opportunity_scorer.py](backend/services/analytics/opportunity_scorer.py)
- [backend/services/gsc_service.py](backend/services/gsc_service.py)
- [backend/services/integrations/wix/blog.py](backend/services/integrations/wix/blog.py)
- [backend/services/integrations/wix/blog_publisher.py](backend/services/integrations/wix/blog_publisher.py)
- [backend/services/seo_tools/serp_gap_service.py](backend/services/seo_tools/serp_gap_service.py)
- [backend/services/seo_tools/serpbase_service.py](backend/services/seo_tools/serpbase_service.py)
- [backend/services/wix_service.py](backend/services/wix_service.py)
- [docs-site/docs/about.md](docs-site/docs/about.md)
- [docs-site/docs/getting-started/configuration.md](docs-site/docs/getting-started/configuration.md)
- [docs-site/docs/getting-started/first-steps.md](docs-site/docs/getting-started/first-steps.md)
- [docs-site/docs/getting-started/installation.md](docs-site/docs/getting-started/installation.md)
- [frontend/env_template.txt](frontend/env_template.txt)
- [frontend/src/components/BlogWriter/BlogWriterUtils/PublishContent.tsx](frontend/src/components/BlogWriter/BlogWriterUtils/PublishContent.tsx)

</details>



## Purpose and Scope
This page covers the technical requirements, installation steps, environment configuration, and startup procedures for running the ALwrity digital marketing content OS locally. It details setting up the Python FastAPI backend, Node.js React frontend, configuring required API keys, initializing user databases, and executing the startup scripts (`start_alwrity_backend.py` and `npm start`).

Sources: `[.github/README.md:70-92]`, `[.github/CONTRIBUTING.md:24-55]`, `[docs-site/docs/getting-started/installation.md:1-17]`

---

## 1. System Prerequisites
Before initializing the monorepo locally, verify that your development environment satisfies the minimum system requirements:
* **Operating System**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 18.04+).
* **Python**: Version 3.10 or higher (Python 3.12 recommended; note that Python 3.14 fails to build Pillow).
* **Node.js**: Version 18 or higher with `npm`.
* **Git**: Latest stable release.
* **Hardware**: Minimum 4GB RAM (8GB recommended), 2GB free disk space.

Sources: `[docs-site/docs/getting-started/installation.md:9-16]`

---

## 2. Repository Structure & Cloning
Clone the repository and inspect the primary monorepo directories containing the backend service and frontend application:

```bash
git clone https://github.com/AJaySi/AI-Writer.git
cd AI-Writer
```

The key directories involved in local setup are:
* `backend/`: FastAPI application, database utilities, and AI service integration modules.
* `frontend/`: React 18+ TypeScript application using Material-UI and CopilotKit.
* `docs-site/`: MkDocs documentation sources.

Sources: `[.github/CONTRIBUTING.md:34-37]`, `[docs-site/docs/getting-started/installation.md:59-67]`

---

## 3. Backend Installation & Environment Setup

### Virtual Environment & Dependencies
Navigate to the backend directory, create a Python virtual environment, activate it, and install dependencies from `requirements.txt`:

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

Sources: `[.github/CONTRIBUTING.md:38-42]`, `[docs-site/docs/getting-started/installation.md:74-89]`

### Backend Environment Configuration
Copy `backend/env_template.txt` to `backend/.env` and configure your API keys and security parameters:

```bash
cp env_template.txt .env
```

Key environment variables required for backend execution include:
* `GEMINI_API_KEY`: Primary AI text generation provider key (Google AI Studio).
* `OAUTH_TOKEN_ENCRYPTION_KEY`: Fernet encryption key used to secure OAuth tokens at rest for integrations like Wix and WordPress. Generate via:
  `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`
* `DATABASE_URL`: SQLite connection string (`sqlite:///./alwrity.db`).
* Optional research keys: `EXA_API_KEY`, `TAVILY_API_KEY`, `SERPER_API_KEY`, `SERPBASE_API_KEY`.

Sources: `[backend/env_template.txt:1-49]`, `[docs-site/docs/getting-started/installation.md:91-136]`

### Database Initialization
Initialize the local SQLite database and alpha subscription tiers using the database setup utility:

```bash
python -c "from services.database import initialize_database; initialize_database()"
python scripts/init_alpha_subscription_tiers.py
```

Sources: `[docs-site/docs/getting-started/installation.md:138-146]`

---

## 4. Frontend Installation & Configuration

### Node Dependencies & Environment
Open a new terminal window, navigate to the `frontend/` directory, install node modules, and set up the frontend environment configuration:

```bash
cd frontend
npm install
cp env_template.txt .env
```

Configure `frontend/.env` with your API base URL and Clerk authentication keys:
* `REACT_APP_API_BASE_URL=http://localhost:8000`
* `REACT_APP_CLERK_PUBLISHABLE_KEY=your_clerk_publishable_key_here`

> **Note**: Clerk authentication is currently required on startup. Local bypass support is planned for subsequent releases.

Sources: `[.github/CONTRIBUTING.md:44-48]`, `[docs-site/docs/getting-started/installation.md:159-202]`, `[frontend/env_template.txt:1-7]`

---

## 5. Execution & Startup Sequence

### Running the Backend Server
Start the FastAPI backend server using the orchestration script `start_alwrity_backend.py`:

```bash
cd backend
python start_alwrity_backend.py
```

The backend starts on `http://localhost:8000` with interactive API documentation hosted at `/api/docs` or `/docs`.

Sources: `[.github/README.md:79-86]`, `[docs-site/docs/getting-started/installation.md:148-157]`

### Running the Frontend Development Server
In your second terminal window, start the React development server:

```bash
cd frontend
npm start
```

The frontend application loads on `http://localhost:3000`.

Sources: `[.github/README.md:79-89]`, `[docs-site/docs/getting-started/installation.md:203-210]`

---

## 6. Architecture & Data Flow Startup Diagram

The following diagram illustrates the sequence of operations when booting up the local development environment, linking human action to code entities.

```mermaid
sequenceDiagram
    participant "Developer" as Dev
    participant "BackendStartup" as start_alwrity_backend_py
    participant "FastAPIApp" as app_py
    participant "DatabaseService" as services_database
    participant "FrontendApp" as ReactClient

    Dev->>BackendStartup: "python start_alwrity_backend.py"
    BackendStartup->>FastAPIApp: "Initialize FastAPI instance"
    FastAPIApp->>DatabaseService: "initialize_database()"
    DatabaseService->>DatabaseService: "Create sqlite3 alwrity.db"
    BackendStartup--v: "Server active on http://localhost:8000"
    
    Dev->>ReactClient: "npm start"
    ReactClient->>FastAPIApp: "HTTP REST API & Auth handshake (http://localhost:8000)"
    FastAPIApp-->>ReactClient: "Return JSON responses & UI assets"
```
Sources: `[.github/README.md:79-89]`, `[docs-site/docs/getting-started/installation.md:138-157]`, `[docs-site/docs/getting-started/installation.md:203-210]`

---

## 7. Verification & Health Checks
After starting both servers, verify system operational status:
1. **Backend Health Check**: Navigate to `http://localhost:8000/health` (expected response: `{"status": "healthy"}`).
2. **Interactive API Docs**: Verify OpenAPI spec at `http://localhost:8000/docs`.
3. **Frontend Connection**: Open `http://localhost:3000` and ensure the dashboard loads without WebSocket or CORS connectivity errors in the browser console.

Sources: `[docs-site/docs/getting-started/installation.md:212-237]`

---

# Page: Documentation Site & Contributor Workflow

# Documentation Site & Contributor Workflow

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
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [docs-site/README.md](docs-site/README.md)
- [docs-site/docs/assets/installation/install-clone.png](docs-site/docs/assets/installation/install-clone.png)
- [docs-site/docs/features/blog-writer/overview.md](docs-site/docs/features/blog-writer/overview.md)
- [docs-site/docs/features/podcast-maker/api-reference.md](docs-site/docs/features/podcast-maker/api-reference.md)
- [docs-site/docs/features/podcast-maker/implementation-overview.md](docs-site/docs/features/podcast-maker/implementation-overview.md)
- [docs-site/docs/features/podcast-maker/overview.md](docs-site/docs/features/podcast-maker/overview.md)
- [docs-site/docs/features/podcast-maker/persona-journey-host.md](docs-site/docs/features/podcast-maker/persona-journey-host.md)
- [docs-site/docs/features/podcast-maker/persona-journey-producer.md](docs-site/docs/features/podcast-maker/persona-journey-producer.md)
- [docs-site/docs/features/podcast-maker/workflow-guide.md](docs-site/docs/features/podcast-maker/workflow-guide.md)
- [docs-site/docs/features/sif-agents/agent-directory.md](docs-site/docs/features/sif-agents/agent-directory.md)
- [docs-site/docs/features/sif-agents/committee-system.md](docs-site/docs/features/sif-agents/committee-system.md)
- [docs-site/docs/features/sif-agents/content-guardian.md](docs-site/docs/features/sif-agents/content-guardian.md)
- [docs-site/docs/features/sif-agents/overview.md](docs-site/docs/features/sif-agents/overview.md)
- [docs-site/docs/features/sif-agents/semantic-indexing.md](docs-site/docs/features/sif-agents/semantic-indexing.md)
- [docs-site/docs/features/sif-agents/test-your-indexing.md](docs-site/docs/features/sif-agents/test-your-indexing.md)
- [docs-site/docs/getting-started/quick-start.md](docs-site/docs/getting-started/quick-start.md)
- [docs-site/docs/guides/troubleshooting.md](docs-site/docs/guides/troubleshooting.md)
- [docs-site/docs/index.md](docs-site/docs/index.md)
- [docs-site/mkdocs.yml](docs-site/mkdocs.yml)

</details>



## Purpose & Scope
This page details the architecture of ALwrity's documentation site, its underlying MkDocs configuration, automated deployment pipelines via GitHub Actions, and the standardized contribution workflows, issue templates, and coding standards defined across the repository.

---

## 1. Documentation Site (`docs-site/`) & MkDocs Configuration

The ALwrity documentation site is built using **MkDocs** with the **Material for MkDocs** theme, located in the `docs-site/` directory (`[docs-site/mkdocs.yml:1-170]()`). The site configuration establishes a multi-level navigation tree, custom branding, and full support for advanced Markdown features including syntax highlighting, tabbed content, and Mermaid diagrams.

### Theme & Markdown Extensions
The site utilizes the `material` theme (`[docs-site/mkdocs.yml:13-14]`) with light and dark mode switching schemes (`[docs-site/mkdocs.yml:15-29]()`), navigation tabs (`[docs-site/mkdocs.yml:31]()`), and code copying features (`[docs-site/mkdocs.yml:39]()`). Markdown extensions include:
- `pymdownx.superfences` with custom Mermaid fence formatting (`[docs-site/mkdocs.yml:63-67]()`).
- `pymdownx.tabbed` for alternative tab styles (`[docs-site/mkdocs.yml:68-73]()`).
- `pymdownx.tasklist` for interactive task lists (`[docs-site/mkdocs.yml:85-86]()`).

```mermaid
flowchart TD
    A["mkdocs.yml Config"] --> B["Material Theme Engine"]
    B --> C["Markdown Extensions"]
    C --> D["pymdownx.superfences (Mermaid)"]
    C --> E["pymdownx.tabbed (Code/Content Tabs)"]
    C --> F["pymdownx.highlight (Syntax Highlighting)"]
    B --> G["Static HTML Site Output"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style G fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1.2.1: MkDocs Build Pipeline Architecture.*

Sources: `[docs-site/mkdocs.yml:1-170]()`

---

## 2. GitHub Actions Documentation Pipeline (`.github/workflows/docs.yml`)

Documentation building and deployment are fully automated using GitHub Actions (`[.github/workflows/docs.yml:1-67]()`). The workflow runs on pushes and pull requests to the `main` branch when changes occur in `docs/**`, `docs-site/**`, or `mkdocs.yml` (`[.github/workflows/docs.yml:3-9]()`).

### Pipeline Stages
1. **Build Job**: Provisions an `ubuntu-latest` runner (`[.github/workflows/docs.yml:23]()`), sets up Python 3.10 (`[.github/workflows/docs.yml:30-33]()`), installs `mkdocs` and `mkdocs-material` (`[.github/workflows/docs.yml:35-39]()`), and compiles the static site using `mkdocs build` (`[.github/workflows/docs.yml:45-48]()`). The output is uploaded as a GitHub Pages artifact (`[.github/workflows/docs.yml:50-52]()`).
2. **Deploy Job**: Deploys the built artifact to GitHub Pages when executed on the `main` branch (`[.github/workflows/docs.yml:55-67]()`).

```mermaid
sequenceDiagram
    autonumber
    participant Git as "GitHub Repository (main)"
    participant GH as "GitHub Actions (.github/workflows/docs.yml)"
    participant MkDocs as "MkDocs Build Engine"
    participant Pages as "GitHub Pages"

    Git->>GH: Push / PR (paths: docs/**, docs-site/**, mkdocs.yml)
    GH->>MkDocs: Setup Python 3.10 & Install mkdocs-material
    MkDocs->>MkDocs: Execute `mkdocs build --site-dir ../site`
    MkDocs->>GH: Upload Artifact (site/)
    alt branch == main
        GH->>Pages: Deploy to github-pages environment
    end
```
*Figure 1.2.2: Documentation Deployment Workflow Sequence.*

Sources: `[.github/workflows/docs.yml:1-67]()`

---

## 3. Contribution Guidelines & Standards (`.github/CONTRIBUTING.md`)

ALwrity welcomes community contributions through standardized GitHub workflows (`[.github/CONTRIBUTING.md:1-23]()`). Contributors must adhere to strict coding guidelines across backend and frontend stacks.

### Coding Standards

| Stack | Standard / Rule | Implementation Detail |
| --- | --- | --- |
| **Python (Backend)** | PEP 8 & Black | Use type hints for all function parameters/return values (`[.github/CONTRIBUTING.md:58-60]()`), Google-style docstrings (`[.github/CONTRIBUTING.md:61]()`), and SQLAlchemy ORM (`[.github/CONTRIBUTING.md:65]()`). |
| **TypeScript/React (Frontend)** | Strict Mode | Functional components with hooks, Material-UI theming (`[.github/CONTRIBUTING.md:67-71]()`), no `any` types (`[.github/CONTRIBUTING.md:68]()`), and Jest / React Testing Library (`[.github/CONTRIBUTING.md:74]()`). |
| **ALwrity-Specific** | AI & Security | Graceful rate-limit handling (`[.github/CONTRIBUTING.md:77]()`), input sanitization (`[.github/CONTRIBUTING.md:78,81]()`), and rigorous contextuality validation. |

Sources: `[.github/CONTRIBUTING.md:1-182]()`

---

## 4. Governance: Issues, PR Templates & Security Policies

Repository governance is maintained via structured issue templates, pull request checklists, and explicit security reporting channels.

### Security Policy & Vulnerability Reporting (`.github/SECURITY.md`)
- Supported versions are strictly tracked (version `1.0.x`) (`[.github/SECURITY.md:5-10]()`).
- Vulnerabilities must **not** be reported via public GitHub issues (`[.github/SECURITY.md:16-17]()`); they must be reported privately to `security@alwrity.com` (`[.github/SECURITY.md:19-20]()`).
- Core security measures include Clerk/JWT authentication, rate limiting, SQL injection protection via SQLAlchemy ORM, and secure AI API key handling (`[.github/SECURITY.md:60-76]()`).

### Code of Conduct (`.github/CODE_OF_CONDUCT.md`)
- Enforces the Contributor Covenant version 2.0 (`[.github/CODE_OF_CONDUCT.md:1,69]()`).
- Establishes clear enforcement tiers ranging from correction warnings to permanent bans administered by community leaders (`[.github/CODE_OF_CONDUCT.md:27-66]()`).

Sources: `[.github/SECURITY.md:1-114]`, `[.github/CODE_OF_CONDUCT.md:1-75]()`

---

# Page: Platform Architecture

# Platform Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/Procfile](backend/Procfile)
- [backend/alwrity_utils/dependency_manager.py](backend/alwrity_utils/dependency_manager.py)
- [backend/alwrity_utils/production_optimizer.py](backend/alwrity_utils/production_optimizer.py)
- [backend/alwrity_utils/router_manager.py](backend/alwrity_utils/router_manager.py)
- [backend/api/__init__.py](backend/api/__init__.py)
- [backend/app.py](backend/app.py)
- [backend/gunicorn_config.py](backend/gunicorn_config.py)
- [backend/main.py](backend/main.py)
- [backend/render-build.sh](backend/render-build.sh)
- [backend/requirements-podcast.txt](backend/requirements-podcast.txt)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/services/blog_writer/research/exa_provider.py](backend/services/blog_writer/research/exa_provider.py)
- [backend/start_alwrity_backend.py](backend/start_alwrity_backend.py)
- [backend/utils/stability_utils.py](backend/utils/stability_utils.py)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/shared/FeatureRoute.tsx](frontend/src/components/shared/FeatureRoute.tsx)
- [frontend/src/components/shared/ProtectedRoute.tsx](frontend/src/components/shared/ProtectedRoute.tsx)
- [frontend/src/utils/demoMode.ts](frontend/src/utils/demoMode.ts)

</details>



This page outlines the core technical architecture of ALwrity, covering the FastAPI backend bootstrapping process, modular router management [backend/alwrity_utils/router_manager.py:1-50](), feature flags (`ALWRITY_ENABLED_FEATURES`) [backend/app.py:38-44](), multi-tenant database handling, authentication middleware, the React frontend shell (`frontend/src/App.tsx`) [frontend/src/App.tsx:1-40](), and deployment workflows (`backend/render-build.sh`) [backend/render-build.sh:1-43](). 

ALwrity is built as an AI-powered digital-marketing content operating system, pairing a modular Python FastAPI backend with a React Single Page Application (SPA). The sections below provide high-level summaries of each foundational component and link to specialized child pages for deep technical specifications.

---

## 2.1. Backend Bootstrap, Feature Flags & Router Manager

The backend application starts via `backend/start_alwrity_backend.py` [backend/start_alwrity_backend.py:1-22]() or directly through `backend/app.py` [backend/app.py:1-36](). The application initializes global typing constructs [backend/app.py:11-16](), loads environment variables [backend/app.py:18-28](), and evaluates the `ALWRITY_ENABLED_FEATURES` environment variable [backend/app.py:38-44]() to determine whether to run in `full` mode or a resource-efficient `feature-only` mode (such as `podcast`-only mode).

The `RouterManager` [backend/alwrity_utils/router_manager.py:1-13]() dynamically registers core and optional FastAPI routers [backend/alwrity_utils/router_manager.py:15-74]() based on the active feature flags, preventing heavy AI model registries or unused studio modules from consuming server memory.

```mermaid
title "Backend Initialization and Router Registration Flow"
graph TD
    A["start_alwrity_backend.py"] -->|Executes| B["backend/app.py"]
    B -->|Calls| C["get_enabled_features()"]
    C -->|Evaluates| D{"_is_full_mode()"}
    D -->|True| E["Load CORE & OPTIONAL Registries"]
    D -->|False| F["Load Lean/Feature-Specific Registry"]
    E --> G["RouterManager(app)"]
    F --> G
    G -->|Mounts| H["FastAPI app Instance"]
```

For details, see [Backend Bootstrap, Feature Flags & Router Manager](#2.1).

Sources: `backend/app.py` [backend/app.py:1-57](), `backend/start_alwrity_backend.py` [backend/start_alwrity_backend.py:1-50](), `backend/alwrity_utils/router_manager.py` [backend/alwrity_utils/router_manager.py:1-50]()

---

## 2.2. Multi-Tenant Database & Workspaces

ALwrity utilizes SQLAlchemy [backend/requirements.txt:23-24]() to manage database connections and models. The persistence layer supports multi-tenant isolation through per-user SQLite database engines, isolated workspace directory paths for generated assets, and automated migration scripts. 

Database setup scripts (`services/database.py`) [backend/main.py:102-104]() handle initialization, connection pooling, and session teardown lifecycle hooks across API endpoints.

For details, see [Multi-Tenant Database & Workspaces](#2.2).

Sources: `backend/requirements.txt` [backend/requirements.txt:22-25](), `backend/main.py` [backend/main.py:100-105]()

---

## 2.3. Middleware, Auth & API Key Injection

Request lifecycles are governed by a stack of custom middleware layered onto the FastAPI application (`backend/main.py`) [backend/main.py:174-180](). Security and authentication are enforced via Clerk integration (`fastapi-clerk-auth`) [backend/requirements.txt:18-21](), validating JSON Web Tokens (JWT) on protected routes. 

Additional middleware layers handle CORS origins (supporting dynamic tunnels like ngrok) [backend/main.py:156-180](), rate limiting [backend/main.py:184](), structured logging (`loguru`) [backend/app.py:76](), and per-user API key context injection for third-party LLM and media providers.

For details, see [Middleware, Auth & API Key Injection](#2.3).

Sources: `backend/main.py` [backend/main.py:147-190](), `backend/requirements.txt` [backend/requirements.txt:17-21]()

---

## 2.4. Frontend Shell: Routing, API Client & Shared UI

The frontend application (`frontend/src/App.tsx`) [frontend/src/App.tsx:1-40]() acts as the single-page shell enclosing provider contexts (`OnboardingProvider`, `SubscriptionProvider`) [frontend/src/App.tsx:7-8](), client-side routing, and CopilotKit integration wrappers [frontend/src/App.tsx:11](). 

Route protection is enforced via `ProtectedRoute` [frontend/src/components/shared/ProtectedRoute.tsx:1-15]() and `FeatureRoute` [frontend/src/utils/demoMode.ts:91-94](), which inspect authentication state and feature flags (`demoMode.ts`) [frontend/src/utils/demoMode.ts:53-86]() to conditionally render studio dashboards or redirect users to onboarding flows.

```mermaid
title "Frontend App Tree and Route Protection Hierarchy"
graph TD
    A["App.tsx"] -->|Wraps| B["ClerkProvider"]
    B --> C["SubscriptionProvider"]
    C --> D["OnboardingProvider"]
    D --> E["BrowserRouter"]
    E --> F["ProtectedRoute.tsx"]
    F -->|Validates| G["useAuth() & shouldSkipOnboarding()"]
    G -->|Authorized| H["Lazy Loaded Studio Components"]
```

For details, see [Frontend Shell: Routing, API Client & Shared UI](#2.4).

Sources: `frontend/src/App.tsx` [frontend/src/App.tsx:1-40](), `frontend/src/components/shared/ProtectedRoute.tsx` [frontend/src/components/shared/ProtectedRoute.tsx:1-15](), `frontend/src/utils/demoMode.ts` [frontend/src/utils/demoMode.ts:50-95]()

---

## 2.5. Deployment & Operations

ALwrity supports containerized and cloud deployments (such as Render) utilizing `Procfile` [backend/Procfile:1-2](), Gunicorn with Uvicorn workers (`gunicorn_config.py`) [backend/gunicorn_config.py:1-15](), and build orchestration scripts (`backend/render-build.sh`) [backend/render-build.sh:1-43](). 

To optimize container build times and memory footprints on free-tier infrastructure, dependencies are modularized across requirements files (`requirements.txt` [backend/requirements.txt:1-14] vs `requirements-podcast.txt` [backend/requirements-podcast.txt:1-22]), allowing lean deployments to omit heavy NLP and machine learning packages.

For details, see [Deployment & Operations](#2.5).

Sources: `backend/Procfile` [backend/Procfile:1-2](), `backend/render-build.sh` [backend/render-build.sh:1-43](), `backend/gunicorn_config.py` [backend/gunicorn_config.py:1-30](), `backend/requirements.txt` [backend/requirements.txt:1-15](), `backend/requirements-podcast.txt` [backend/requirements-podcast.txt:1-25]()

---

# Page: Backend Bootstrap, Feature Flags & Router Manager

# Backend Bootstrap, Feature Flags & Router Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alwrity_utils/__init__.py](backend/alwrity_utils/__init__.py)
- [backend/alwrity_utils/dependency_manager.py](backend/alwrity_utils/dependency_manager.py)
- [backend/alwrity_utils/feature_profiles.py](backend/alwrity_utils/feature_profiles.py)
- [backend/alwrity_utils/feature_registry.py](backend/alwrity_utils/feature_registry.py)
- [backend/alwrity_utils/feature_runtime.py](backend/alwrity_utils/feature_runtime.py)
- [backend/alwrity_utils/production_optimizer.py](backend/alwrity_utils/production_optimizer.py)
- [backend/alwrity_utils/router_manager.py](backend/alwrity_utils/router_manager.py)
- [backend/app.py](backend/app.py)
- [backend/main.py](backend/main.py)
- [backend/services/integrations/wix/ricos_converter.py](backend/services/integrations/wix/ricos_converter.py)
- [backend/services/linkedin/content_parser.py](backend/services/linkedin/content_parser.py)
- [backend/services/linkedin/video_generation/__init__.py](backend/services/linkedin/video_generation/__init__.py)
- [backend/services/linkedin/video_generation/linkedin_video_storage.py](backend/services/linkedin/video_generation/linkedin_video_storage.py)
- [backend/services/startup_health.py](backend/services/startup_health.py)
- [backend/services/user_api_key_context.py](backend/services/user_api_key_context.py)
- [backend/start_alwrity_backend.py](backend/start_alwrity_backend.py)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/shared/FeatureRoute.tsx](frontend/src/components/shared/FeatureRoute.tsx)
- [frontend/src/components/shared/ProtectedRoute.tsx](frontend/src/components/shared/ProtectedRoute.tsx)
- [frontend/src/utils/demoMode.ts](frontend/src/utils/demoMode.ts)

</details>



## Purpose and Scope
This page covers the backend application bootstrap sequence (`backend/app.py` [backend/app.py:1-]()), startup orchestration (`backend/start_alwrity_backend.py` [backend/start_alwrity_backend.py:1-]()), feature flagging and registry mechanics (`backend/alwrity_utils/feature_registry.py` [backend/alwrity_utils/feature_registry.py:1-](), `backend/alwrity_utils/feature_profiles.py` [backend/alwrity_utils/feature_profiles.py:1-]()), dynamic router inclusion via `RouterManager` (`backend/alwrity_utils/router_manager.py` [backend/alwrity_utils/router_manager.py:1-]()), lean versus full execution modes, and platform health check endpoints (`backend/services/startup_health.py` [backend/services/startup_health.py:1-]()).

---

## 1. Startup Sequence & App Bootstrap

The application boots via `backend/app.py` [backend/app.py:1-]() or `backend/start_alwrity_backend.py` [backend/start_alwrity_backend.py:1-](). Early startup initializes global type annotations (`typing`, `builtins`) to support FastAPI type evaluations, reads multi-source environment variables (`.env` files in root and `backend/`), and checks feature flags before importing resource-heavy modules.

```mermaid
graph TD
    A["Environment Init"] --> B{"Check ALWRITY_ENABLED_FEATURES"}
    B -->|All Mode| C["Load Full Feature Set & Heavy Services"]
    B -->|Lean Mode| D["Load Essential Core & Selected Routers"]
    C --> E["FastAPI app instantiation"]
    D --> E
    E --> F["RouterManager.include_routers()"]
    F --> G["Health Endpoints & Middleware Registration"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G default;
```
*Sources: `backend/app.py:1-188`, `backend/start_alwrity_backend.py:1-170`*

### Early Environment & Logging Bootstrap
1. **Global Type Injection**: Ensures constructs like `Optional`, `List`, `Dict`, `Any`, and `Union` are present in `builtins` for Pydantic/FastAPI introspection [backend/app.py:1-17]().
2. **Dotenv Loading**: Loads configuration from `backend/.env` and project root `.env` without overriding existing container environment variables (such as Render's assigned `PORT`) [backend/app.py:18-29]().
3. **Memory & Log Configuration**: Evaluates current resident set size (RSS) via `psutil` if available, initializes `loguru` clean logging configs, and sets `LOG_LEVEL` to `WARNING` in feature-only modes to suppress verbose persona debug outputs [backend/app.py:30-89]().

---

## 2. Feature Registry & Profiles

ALwrity supports both **Full Mode** (all content studios and AI modules enabled) and **Lean/Feature-Only Mode** (running single services like podcast maker or blog writer to conserve memory).

### Feature Groups and Profile Mappings
Features are registered in `backend/alwrity_utils/feature_registry.py` [backend/alwrity_utils/feature_registry.py:1-]() using `FeatureGroup` dataclasses. Each group declares associated routers, startup hooks, and optional services.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Environment & Configuration"]
        ENV["ALWRITY_ENABLED_FEATURES=podcast,blog_writer"]
    end

    subgraph CodeEntitySpace["backend/alwrity_utils"]
        FP["parse_feature_profiles()"]
        FR["FEATURE_GROUPS registry"]
        RM["RouterManager.include_routers()"]
    end

    ENV --> FP
    FP -->|Parsed Tokens| FR
    FR -->|Matched Groups| RM
    RM -->|Mounts APIRouter| FastAPIApp["FastAPI app instance"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class ENV,FP,FR,RM,FastAPIApp default;
```
*Sources: `backend/alwrity_utils/feature_registry.py:23-90`, `backend/alwrity_utils/feature_profiles.py:45-62`*

### Feature Registry Structure
| Feature Key | Routers / Modules | Startup Hooks | Optional Services |
| :--- | :--- | :--- | :--- |
| `core` | `api.component_logic`, `api.subscription`, `api.onboarding_utils.step3_routes`, `api.research.router` | `services.database:init_database` | `services.scheduler:get_scheduler` |
| `podcast` | `api.podcast.router` | — | — |
| `blog_writer` | `api.blog_writer.router`, `api.blog_writer.seo_analysis` | — | — |
| `linkedin` | `routers.linkedin`, `api.linkedin_image_generation`, `api.linkedin_video_generation` | — | — |

*Sources: `backend/alwrity_utils/feature_registry.py:23-77`*

---

## 3. Router Manager

The `RouterManager` (`backend/alwrity_utils/router_manager.py` [backend/alwrity_utils/router_manager.py:1-]()) inspects active feature flags during startup and selectively imports and mounts FastAPI `APIRouter` instances into the main application.

```mermaid
graph LR
    RM["RouterManager"] -->|Reads env| FE["get_enabled_features()"]
    FE -->|Filters| CR["CORE_ROUTER_REGISTRY"]
    FE -->|Filters| OR["OPTIONAL_ROUTER_REGISTRY"]
    CR -->|app.include_router| FA["FastAPI app"]
    OR -->|app.include_router| FA

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class RM,FE,CR,OR,FA default;
```
*Sources: `backend/alwrity_utils/router_manager.py:15-74`, `backend/alwrity_utils/router_manager.py`*

### Dynamic Route Inclusion Logic
- `RouterManager` iterates through `CORE_ROUTER_REGISTRY` and `OPTIONAL_ROUTER_REGISTRY` [backend/alwrity_utils/router_manager.py:15-74]().
- If a router's required feature set intersects with the user's active `ALWRITY_ENABLED_FEATURES` profile, `RouterManager` dynamically imports the target module string (e.g., `api.podcast.router` [backend/alwrity_utils/router_manager.py:68]()) and invokes `app.include_router()`.
- Unselected routers are omitted entirely from memory, substantially lowering RAM consumption on constrained PaaS environments like Render or HuggingFace Spaces.

---

## 4. Lean vs Full Mode Execution

The application decides whether to boot resource-heavy dependencies (such as spaCy, NLTK models, txtai semantic search, and local Qwen LLMs) based on `should_bootstrap_linguistic_models()` and `should_bootstrap_local_llm_models()` in `backend/start_alwrity_backend.py` [backend/start_alwrity_backend.py:52-90]().

- **Full Mode (`all`)**: Boots complete multi-tenant database engines, SIF semantic indexing, background task schedulers, and all content creation studios.
- **Lean / Single Feature Mode**: Skips local LLM caching and heavy NLP analyzer setup if the enabled feature set does not require them (e.g., a podcast-only deployment) [backend/start_alwrity_backend.py:60-63]() [backend/start_alwrity_backend.py:87-89]().

---

## 5. Health Endpoints & Startup Verification

Startup validation and runtime health are handled by `backend/services/startup_health.py` [backend/services/startup_health.py:1-](). 

```mermaid
graph TD
    SH["Startup Check Triggered"] --> WR["_check_workspace_root()"]
    WR --> DB["_check_db_access()"]
    DB --> SCH["_check_schema_for_user()"]
    SCH --> AK["_check_production_api_key_loading()"]
    AK --> RES{"All Checks Passed?"}
    RES -->|Yes| OK["Server Startup Success"]
    RES -->|No| FAIL["Log Errors / Fail Fast"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class SH,WR,DB,SCH,AK,RES,OK,FAIL default;
```
*Sources: `backend/services/startup_health.py:55-178`*

### Key Health Validation Checks
1. **Workspace Root Check**: Verifies that `WORKSPACE_DIR` exists, is writable, and executes a write probe (`.startup_health_write_probe`) [backend/services/startup_health.py:55-77]().
2. **Database Connectivity**: Confirms single-tenant connection engines or multi-tenant SQLite workspace path resolutions via `SELECT 1` queries [backend/services/startup_health.py:105-147]().
3. **Schema Inspection**: Validates required database tables (`onboarding_sessions`, `daily_workflow_plans`) and necessary columns using SQLAlchemy's inspector [backend/services/startup_health.py:22-25]() [backend/services/startup_health.py:79-103]().
4. **Fail-Fast Policy**: Controlled by `ALWRITY_FAIL_FAST_STARTUP` or `APP_ENV=production` environments; if critical checks fail in production, the application aborts startup immediately [backend/services/startup_health.py:44-49]().

---

## Sources
- `backend/app.py:1-188`
- `backend/start_alwrity_backend.py:1-170`
- `backend/alwrity_utils/feature_registry.py:23-77`
- `backend/alwrity_utils/feature_profiles.py:45-62`
- `backend/alwrity_utils/router_manager.py:15-74`
- `backend/services/startup_health.py:55-178`

---

# Page: Multi-Tenant Database & Workspaces

# Multi-Tenant Database & Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alwrity_utils/database_setup.py](backend/alwrity_utils/database_setup.py)
- [backend/alwrity_utils/environment_setup.py](backend/alwrity_utils/environment_setup.py)
- [backend/api/subscription/__init__.py](backend/api/subscription/__init__.py)
- [backend/api/subscription/routes/payment.py](backend/api/subscription/routes/payment.py)
- [backend/api/youtube/handlers/audio.py](backend/api/youtube/handlers/audio.py)
- [backend/api/youtube/handlers/avatar.py](backend/api/youtube/handlers/avatar.py)
- [backend/api/youtube/handlers/images.py](backend/api/youtube/handlers/images.py)
- [backend/api/youtube/paths.py](backend/api/youtube/paths.py)
- [backend/api/youtube/router.py](backend/api/youtube/router.py)
- [backend/check_cols.py](backend/check_cols.py)
- [backend/check_tables.py](backend/check_tables.py)
- [backend/middleware/logging_middleware.py](backend/middleware/logging_middleware.py)
- [backend/scripts/debug_usage_v2.py](backend/scripts/debug_usage_v2.py)
- [backend/scripts/inspect_user_db.py](backend/scripts/inspect_user_db.py)
- [backend/scripts/verify_db_path.py](backend/scripts/verify_db_path.py)
- [backend/services/database.py](backend/services/database.py)
- [backend/services/intelligence/agents/core_agent_framework.py](backend/services/intelligence/agents/core_agent_framework.py)
- [backend/services/intelligence/agents/specialized/base.py](backend/services/intelligence/agents/specialized/base.py)
- [backend/services/intelligence/agents/specialized/content_guardian.py](backend/services/intelligence/agents/specialized/content_guardian.py)
- [backend/services/intelligence/sif_integration.py](backend/services/intelligence/sif_integration.py)
- [backend/services/research/deep_crawl_service.py](backend/services/research/deep_crawl_service.py)
- [backend/services/scheduler/core/scheduler.py](backend/services/scheduler/core/scheduler.py)
- [backend/services/scheduler/executors/deep_competitor_analysis_executor.py](backend/services/scheduler/executors/deep_competitor_analysis_executor.py)
- [backend/services/user_workspace_manager.py](backend/services/user_workspace_manager.py)
- [backend/services/workspace_dirs.py](backend/services/workspace_dirs.py)
- [backend/services/workspace_paths.py](backend/services/workspace_paths.py)
- [backend/services/youtube/youtube_oauth_service.py](backend/services/youtube/youtube_oauth_service.py)
- [backend/tests/test_no_import_time_mkdir.py](backend/tests/test_no_import_time_mkdir.py)
- [backend/tests/test_user_workspace_manager.py](backend/tests/test_user_workspace_manager.py)
- [backend/verify_schema.py](backend/verify_schema.py)

</details>



## Purpose and Scope
This document details the multi-tenant architecture of ALwrity, focusing on per-user SQLite database engines, dynamic engine caching, schema auto-migration pipelines, and hierarchical filesystem workspace management. ALwrity isolates each user's data into dedicated SQLite files and workspace directories to guarantee tenant isolation and security.

---

## 1. Workspace Architecture & Directory Layout
ALwrity manages user environments by establishing a clear separation between shared application assets and user-specific workspace roots. Workspace paths are resolved dynamically using utility functions defined in `backend/services/workspace_paths.py` and instantiated via `backend/services/user_workspace_manager.py`.

The core directory structure for a user workspace incorporates dedicated subdirectories for configuration, database storage, assets, media, and raw research cache. 

Sources: `backend/services/workspace_paths.py`, `backend/services/user_workspace_manager.py` [backend/services/user_workspace_manager.py:1-40]()

---

## 2. Per-User SQLite Engines & Session Management
To support multi-tenancy without requiring a heavyweight database cluster, ALwrity provisions a dedicated SQLite database per user. Database engines are cached in memory using a dictionary structure (`_user_engines`) to prevent redundant file handle allocations and overhead.

```mermaid
graph TD
    Title["Figure 1: Multi-Tenant Engine Caching Flow"]
    ClientRequest["HTTP Request with user_id"] --> GetSession["get_session_for_user(user_id)"]
    GetSession --> CheckCache{"user_id in _user_engines?"}
    CheckCache -- "No" --> CreateEngine["create_engine(sqlite:///{db_path})"]
    CreateEngine --> RegisterCache["_user_engines[user_id] = engine"]
    RegisterCache --> RunMigrations["_ensure_daily_workflow_schema() & _ensure_task_history_unique_index()"]
    CheckCache -- "Yes" --> ReturnEngine["Retrieve Cached Engine"]
    RunMigrations --> OpenSession["Sessionmaker(bind=engine)"]
    ReturnEngine --> OpenSession
```
*Sources: `backend/services/database.py` [backend/services/database.py:58-63]()*, `backend/services/database.py` [backend/services/database.py:65-134]()

---

## 3. Automated Schema Migrations & Backfills
Because tenant SQLite files are created dynamically upon onboarding, ALwrity incorporates programmatic schema inspection and lazy auto-migration functions. When a user session is initialized, the database service checks for missing columns or indexes and applies updates on the fly.

Key migration routines include:
- `_ensure_daily_workflow_schema`: Backfills missing columns like `generation_mode`, `committee_agent_count`, `fallback_used`, and `generation_run_id` on the `daily_workflow_plans` table [backend/services/database.py:65-96]().
- `_ensure_task_history_unique_index`: Enforces a unique composite index on `task_history(user_id, task_hash)` by safely inspecting `sqlite_master` and recreating indexes if absent [backend/services/database.py:98-134]().
- `_ensure_scheduler_task_columns`: Backfills execution heartbeat tracking columns (`started_at`, `last_heartbeat`) across all background task models [backend/services/database.py:136-157]().

Sources: `backend/services/database.py` [backend/services/database.py:65-157]()

---

## 4. User Workspace Initialization & Progressive Setup
When a new user registers or completes initial onboarding steps, `UserWorkspaceManager` provisions the filesystem paths, generates default configuration files (`user_config.json`), and triggers database schema creation.

```mermaid
graph TD
    Title["Figure 2: User Workspace Initialization Pipeline"]
    APIEndpoint["User Onboarding Request"] --> WorkspaceMgr["UserWorkspaceManager.create_user_workspace(user_id)"]
    WorkspaceMgr --> ResolveDir["get_user_workspace_dir(user_id)"]
    ResolveDir --> EnsureDirs["ensure_user_workspace_dirs()"]
    EnsureDirs --> WriteConfig["Create user_config.json"]
    WriteConfig --> InitDB["init_user_database(user_id)"]
    InitDB --> CreateTables["EnhancedStrategyBase.metadata.create_all(engine)"]
    CreateTables --> Success["Return Workspace Metadata Dict"]
```
*Sources: `backend/services/user_workspace_manager.py` [backend/services/user_workspace_manager.py:20-81]()*, `backend/services/database.py` [backend/services/database.py:14-55]()*

---

# Page: Middleware, Auth & API Key Injection

# Middleware, Auth & API Key Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/INSTALLATION.md](.github/INSTALLATION.md)
- [.github/TROUBLESHOOTING.md](.github/TROUBLESHOOTING.md)
- [.github/setup_alwrity.bat](.github/setup_alwrity.bat)
- [.github/setup_alwrity.sh](.github/setup_alwrity.sh)
- [backend/api/component_logic.py](backend/api/component_logic.py)
- [backend/api/onboarding_utils/onboarding_summary_service.py](backend/api/onboarding_utils/onboarding_summary_service.py)
- [backend/config/stability_config.py](backend/config/stability_config.py)
- [backend/logging_config.py](backend/logging_config.py)
- [backend/middleware/api_key_injection_middleware.py](backend/middleware/api_key_injection_middleware.py)
- [backend/middleware/auth_middleware.py](backend/middleware/auth_middleware.py)
- [backend/middleware/stability_middleware.py](backend/middleware/stability_middleware.py)
- [backend/scripts/init_alpha_subscription_tiers.py](backend/scripts/init_alpha_subscription_tiers.py)
- [backend/services/analytics/handlers/bing_handler.py](backend/services/analytics/handlers/bing_handler.py)
- [backend/services/linkedin/image_generation/linkedin_image_generator.py](backend/services/linkedin/image_generation/linkedin_image_generator.py)
- [backend/services/linkedin/image_generation/linkedin_image_prompt_builder.py](backend/services/linkedin/image_generation/linkedin_image_prompt_builder.py)
- [backend/services/linkedin/image_generation/linkedin_image_storage.py](backend/services/linkedin/image_generation/linkedin_image_storage.py)
- [backend/services/llm_providers/audio_to_text_generation/gemini_audio_text.py](backend/services/llm_providers/audio_to_text_generation/gemini_audio_text.py)
- [backend/services/llm_providers/image_generation/hf_provider.py](backend/services/llm_providers/image_generation/hf_provider.py)
- [backend/services/llm_providers/image_generation/wavespeed_edit_provider.py](backend/services/llm_providers/image_generation/wavespeed_edit_provider.py)
- [backend/services/llm_providers/image_generation/wavespeed_provider.py](backend/services/llm_providers/image_generation/wavespeed_provider.py)
- [backend/services/llm_providers/main_image_generation.py](backend/services/llm_providers/main_image_generation.py)
- [backend/services/research_preferences_service.py](backend/services/research_preferences_service.py)
- [backend/services/stability_service.py](backend/services/stability_service.py)
- [backend/services/website_analysis_service.py](backend/services/website_analysis_service.py)
- [frontend/src/api/cachedAnalytics.ts](frontend/src/api/cachedAnalytics.ts)
- [frontend/src/components/OnboardingWizard/WebsiteStep/components/AnalysisResultsDisplay.tsx](frontend/src/components/OnboardingWizard/WebsiteStep/components/AnalysisResultsDisplay.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep/components/ContentCharacteristicsSection.tsx](frontend/src/components/OnboardingWizard/WebsiteStep/components/ContentCharacteristicsSection.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep/components/KeyInsightsGrid.tsx](frontend/src/components/OnboardingWizard/WebsiteStep/components/KeyInsightsGrid.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep/components/TargetAudienceAnalysisSection.tsx](frontend/src/components/OnboardingWizard/WebsiteStep/components/TargetAudienceAnalysisSection.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep/utils/renderUtils.tsx](frontend/src/components/OnboardingWizard/WebsiteStep/utils/renderUtils.tsx)

</details>



This page documents the backend middleware pipeline, authentication infrastructure, API key injection mechanism, and logging systems in ALwrity. These components manage user session verification, transient multi-tenant environment variable adjustments for AI providers, request rate limiting, and structured logging.

---

## 1. Authentication Architecture & Clerk Integration

ALwrity uses Clerk for identity management and JWT verification. The authentication layer resides in `backend/middleware/auth_middleware.py` and supports both the `fastapi-clerk-auth` package and a custom PyJWKClient fallback implementation [backend/middleware/auth_middleware.py:1-17]().

### Initialization & Configuration

The `ClerkAuthMiddleware` class inspects environment variables during bootstrap to configure the cryptographic verification keys, expected environment (`prod` vs `development`), and unverified fallback permissions [backend/middleware/auth_middleware.py:29-55]().

```mermaid
graph TD
    A["Environment Bootstrap"] --> B["Extract CLERK_SECRET_KEY & Publishable Key"]
    B --> C{{"CLERK_AUTH_AVAILABLE?"}}
    C -->|Yes| D["Decode Base64 Instance ID"]
    D --> E["Derive JWKS URL & Issuer"]
    E --> F["Initialize ClerkConfig & ClerkHTTPBearer"]
    C -->|No| G["Fallback to Custom PyJWKClient Verification"]
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
    style G fill:#none,stroke:#333,stroke-width:2px
```

*Sources: [backend/middleware/auth_middleware.py:29-105]()*

### Token Verification Flow

When an incoming request presents a Bearer token, `ClerkAuthMiddleware.verify_token(token)` executes validation checks. To guard against JWT header manipulation attacks, the issuer is pinned against the pre-configured publishable key configuration before fetching or validating against remote JWKS endpoints [backend/middleware/auth_middleware.py:112-141]().

*Sources: [backend/middleware/auth_middleware.py:112-141]()*

---

## 2. Per-User API Key Context Injection

Multi-tenant deployments require executing AI workflows using the specific API keys belonging to the authenticated user rather than global server environment variables. The `APIKeyInjectionMiddleware` intercepts requests, extracts the user identity, retrieves tenant-specific keys from the database, and injects them into `os.environ` for the duration of the request lifecycle [backend/middleware/api_key_injection_middleware.py:1-84]().

### Request Lifecycle & Key Injection Pipeline

```mermaid
sequenceDiagram
    participant Client
    participant APIKeyInjectionMiddleware as APIKeyInjectionMiddleware.__call__
    participant ClerkAuth as ClerkAuthMiddleware.verify_token
    participant DB as user_api_keys() Context
    participant App as FastAPI Endpoint

    Client->>APIKeyInjectionMiddleware: HTTP Request with Bearer Token
    APIKeyInjectionMiddleware->>ClerkAuth: Verify Token & Extract user_id
    ClerkAuth-->>APIKeyInjectionMiddleware: Returns User Profile (user_id)
    APIKeyInjectionMiddleware->>DB: Query user-specific API keys
    DB-->>APIKeyInjectionMiddleware: Returns provider keys dict (gemini, openai, etc.)
    Note over APIKeyInjectionMiddleware: Temporarily mutate os.environ with user keys
    APIKeyInjectionMiddleware->>App: call_next(request)
    App-->>APIKeyInjectionMiddleware: HTTP Response
    Note over APIKeyInjectionMiddleware: Restore original os.environ values in finally block
    APIKeyInjectionMiddleware-->>Client: HTTP Response
```

*Sources: [backend/middleware/api_key_injection_middleware.py:80-157]()*

### Fallback & Safety Guarantees

- **Non-Production Bypass**: In local development modes (`DEPLOY_ENV != 'production'`), API key injection is bypassed because keys are loaded directly from local `.env` files [backend/middleware/api_key_injection_middleware.py:115-120]().
- **Exception Safety**: Original environment variable values are saved in local variables and restored within a Python `finally` block, ensuring token leaks cannot occur across concurrent request threads [backend/middleware/api_key_injection_middleware.py:128-157]().

*Sources: [backend/middleware/api_key_injection_middleware.py:115-157]()*

---

## 3. Logging & Stability Middleware

### Structured Logging with Loguru

ALwrity replaces standard Python logging handlers with Loguru using `backend/logging_config.py`. The `InterceptHandler` class reroutes standard library log records into Loguru streams, automatically binding request IDs, job IDs, and user IDs [backend/logging_config.py:13-31]().

In non-verbose mode (`ALWRITY_VERBOSE=false`), noisy third-party libraries (such as `sqlalchemy.engine`, `ai_engine_service`, and various persona generators) are clamped to `WARNING` or `CRITICAL` levels to keep console logs clean for end users [backend/logging_config.py:100-172]().

*Sources: [backend/logging_config.py:1-184]()*

### Stability AI Rate Limiting & Monitoring

Operations targeting Stability AI endpoints (`/api/stability/...`) pass through specialized middleware defined in `backend/middleware/stability_middleware.py`:

1. **`RateLimitMiddleware`**: Tracks rolling request windows using double-ended queues (`collections.deque`) per client identifier (derived from API key prefix or client IP address). Exceeding configured thresholds (default: 150 requests per 10 seconds) triggers a 60-second temporary block and returns an HTTP 429 response with `X-RateLimit-*` headers [backend/middleware/stability_middleware.py:15-111]().
2. **`MonitoringMiddleware`**: Captures request execution durations, counts errors, and injects observability headers (`X-Processing-Time`, `X-Operation`, `X-Request-ID`) into responses [backend/middleware/stability_middleware.py:113-189]().

*Sources: [backend/middleware/stability_middleware.py:15-189]()*

---

# Page: Frontend Shell: Routing, API Client & Shared UI

# Frontend Shell: Routing, API Client & Shared UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/services/analytics/handlers/gsc_handler.py](backend/services/analytics/handlers/gsc_handler.py)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/public/ALwrity-assistive-writing.png](frontend/public/ALwrity-assistive-writing.png)
- [frontend/public/Alwrity-copilot1.png](frontend/public/Alwrity-copilot1.png)
- [frontend/public/Alwrity-copilot2.png](frontend/public/Alwrity-copilot2.png)
- [frontend/public/Alwrity-fact-check.png](frontend/public/Alwrity-fact-check.png)
- [frontend/public/Fact-check1.png](frontend/public/Fact-check1.png)
- [frontend/public/alwrity_research.png](frontend/public/alwrity_research.png)
- [frontend/src/api/client.ts](frontend/src/api/client.ts)
- [frontend/src/api/gsc.ts](frontend/src/api/gsc.ts)
- [frontend/src/components/BlogWriter/BlogWriterPhasesSection.tsx](frontend/src/components/BlogWriter/BlogWriterPhasesSection.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/ActionButtons.tsx](frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/ActionButtons.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/CardExpansionWrapper.tsx](frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/CardExpansionWrapper.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/StrategyErrorBoundary.tsx](frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/StrategyErrorBoundary.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/SystemStatusIndicator.tsx](frontend/src/components/ContentPlanningDashboard/components/SystemStatusIndicator.tsx)
- [frontend/src/components/ErrorBoundary.tsx](frontend/src/components/ErrorBoundary.tsx)
- [frontend/src/components/FacebookWriter/RegisterFacebookActionsEnhanced.tsx](frontend/src/components/FacebookWriter/RegisterFacebookActionsEnhanced.tsx)
- [frontend/src/components/Landing/EnterpriseCTA.tsx](frontend/src/components/Landing/EnterpriseCTA.tsx)
- [frontend/src/components/Landing/FeatureShowcase.tsx](frontend/src/components/Landing/FeatureShowcase.tsx)
- [frontend/src/components/Landing/HeroSection.tsx](frontend/src/components/Landing/HeroSection.tsx)
- [frontend/src/components/Landing/IntroducingAlwrity.tsx](frontend/src/components/Landing/IntroducingAlwrity.tsx)
- [frontend/src/components/Landing/Landing.tsx](frontend/src/components/Landing/Landing.tsx)
- [frontend/src/components/Landing/LandingNav.tsx](frontend/src/components/Landing/LandingNav.tsx)
- [frontend/src/components/Landing/SolopreneurDilemma.tsx](frontend/src/components/Landing/SolopreneurDilemma.tsx)
- [frontend/src/components/LinkedInWriter/RegisterLinkedInActionsEnhanced.tsx](frontend/src/components/LinkedInWriter/RegisterLinkedInActionsEnhanced.tsx)
- [frontend/src/components/LinkedInWriter/components/GrowthEngine/GrowthEnginePanel.tsx](frontend/src/components/LinkedInWriter/components/GrowthEngine/GrowthEnginePanel.tsx)
- [frontend/src/components/MainDashboard/ContentLifecyclePillars.tsx](frontend/src/components/MainDashboard/ContentLifecyclePillars.tsx)
- [frontend/src/components/MainDashboard/components/AnalyticsInsights.tsx](frontend/src/components/MainDashboard/components/AnalyticsInsights.tsx)
- [frontend/src/components/MainDashboard/components/EnhancedTodayModal.tsx](frontend/src/components/MainDashboard/components/EnhancedTodayModal.tsx)
- [frontend/src/components/MainDashboard/components/ToolsModal.tsx](frontend/src/components/MainDashboard/components/ToolsModal.tsx)
- [frontend/src/components/SEODashboard/SEODashboard.tsx](frontend/src/components/SEODashboard/SEODashboard.tsx)
- [frontend/src/components/SEODashboard/components/GSCLoginButton.tsx](frontend/src/components/SEODashboard/components/GSCLoginButton.tsx)
- [frontend/src/components/billing/ComprehensiveAPIBreakdown.tsx](frontend/src/components/billing/ComprehensiveAPIBreakdown.tsx)
- [frontend/src/components/billing/CostOptimizationRecommendations.tsx](frontend/src/components/billing/CostOptimizationRecommendations.tsx)
- [frontend/src/components/shared/AlertsBadge.tsx](frontend/src/components/shared/AlertsBadge.tsx)
- [frontend/src/components/shared/BackgroundJobManager.tsx](frontend/src/components/shared/BackgroundJobManager.tsx)
- [frontend/src/components/shared/BingInsightsCard.tsx](frontend/src/components/shared/BingInsightsCard.tsx)
- [frontend/src/components/shared/CopilotKit/IntegrationExample.tsx](frontend/src/components/shared/CopilotKit/IntegrationExample.tsx)
- [frontend/src/components/shared/CopilotKit/PlatformPersonaChat.tsx](frontend/src/components/shared/CopilotKit/PlatformPersonaChat.tsx)
- [frontend/src/components/shared/CopilotKit/index.ts](frontend/src/components/shared/CopilotKit/index.ts)
- [frontend/src/components/shared/DashboardHeader.tsx](frontend/src/components/shared/DashboardHeader.tsx)
- [frontend/src/components/shared/SearchFilter.tsx](frontend/src/components/shared/SearchFilter.tsx)
- [frontend/src/components/shared/ToolCard.tsx](frontend/src/components/shared/ToolCard.tsx)
- [frontend/src/components/shared/UserBadge.tsx](frontend/src/components/shared/UserBadge.tsx)
- [frontend/src/components/shared/styled.ts](frontend/src/components/shared/styled.ts)
- [frontend/src/components/shared/types.ts](frontend/src/components/shared/types.ts)
- [frontend/src/components/shared/utils.ts](frontend/src/components/shared/utils.ts)
- [frontend/src/stores/seoCopilotStore.ts](frontend/src/stores/seoCopilotStore.ts)
- [frontend/tsconfig.json](frontend/tsconfig.json)

</details>



## Purpose and Scope
This section details the frontend architecture of ALwrity, covering application bootstrap in `App.tsx`, routing hierarchies, authentication gates, Axios-based HTTP transport abstractions in `api/client.ts`, CopilotKit integrations, shared shell widgets, and public landing/pricing surfaces.

---

## 1. Frontend Application Bootstrap & Routing (`App.tsx`, Protected & Feature Routes)
The frontend entry point mounts the React component tree inside Clerk and React Router providers. Routing distinguishes between public marketing surfaces (landing page, pricing, legal terms) and protected application workspaces (content studios, SEO dashboards, planning tools).

Authentication is enforced via Clerk (`@clerk/clerk-react`), where unauthenticated requests hitting protected routes are intercepted. The utility function `isPublicAppRoute()` [frontend/src/api/client.ts:36-39] exempts public paths such as `/`, `/pricing`, `/privacy`, `/terms`, and `/contact` from triggering unauthorized navigation loops.

```mermaid
graph TD
    User["User Request"] --> Router["react-router-dom BrowserRouter"]
    Router --> CheckRoute{"isPublicAppRoute()?"}
    CheckRoute -- Yes --> PublicShell["Render Public Shell (Landing, Pricing)"]
    CheckRoute -- No --> AuthGuard["Clerk <SignedIn> / <SignedOut> Guard"]
    AuthGuard -- Unauthenticated --> RedirectLogin["Redirect to Sign-In / Home"]
    AuthGuard -- Authenticated --> AppShell["Render Protected App Workspaces (<MainDashboard>, <SEODashboard>)"]

    sub:CodeEntities["Code Entities"]
    Router -.-> AppTsx["App.tsx"]
    CheckRoute -.-> ClientTs["frontend/src/api/client.ts:isPublicAppRoute()"]
    AppShell -.-> MainDash["MainDashboard.tsx"]
```
*Sources: [frontend/src/api/client.ts:36-39](), [frontend/package.json:1-79]()*

---

## 2. HTTP Architecture & Client Abstraction (`api/client.ts`)
Network calls to the FastAPI backend are governed by specialized Axios instances tailored for different timeout profiles and concurrency patterns:

- `apiClient`: General CRUD operations with a 60-second timeout [frontend/src/api/client.ts:100-106].
- `aiApiClient`: Extended 3-minute timeout for LLM generation operations [frontend/src/api/client.ts:109-115].
- `longRunningApiClient`: 5-minute timeout for heavy SEO crawling and sitemap analysis [frontend/src/api/client.ts:118-124].
- `pollingApiClient`: Dedicated 60-second client for background task polling [frontend/src/api/client.ts:127-133].

To safeguard against request storms during backend degradation, `api/client.ts` implements a circuit-breaker mechanism (`openBackendCooldown` [frontend/src/api/client.ts:144-154], `isBackendTemporarilyUnavailable` [frontend/src/api/client.ts:142]) that introduces exponential backoff upon encountering 503, 504, or network dropouts.

```mermaid
sequenceDiagram
    participant UI as React Component
    participant Client as apiClient (api/client.ts)
    participant CB as Circuit Breaker
    participant Server as FastAPI Backend

    UI->>Client: apiClient.get('/api/...')
    Client->>CB: isBackendTemporarilyUnavailable()?
    alt Cooldown Active
        CB-->>Client: Reject with buildCooldownError()
        Client-->>UI: Error: Backend temporarily unavailable
    else Cooldown Cleared
        CB->>Server: HTTP Request (with Auth Token)
        alt Success (2xx)
            Server-->>Client: Response Data
            Client->>CB: clearBackendCooldown()
            Client-->>UI: Return response.data
        else Failure (503 / Network Error)
            Server-->>Client: HTTP 503 / Timeout
            Client->>CB: openBackendCooldown(reason)
            Client-->>UI: Throw Axios Error
        end
    end
```
*Sources: [frontend/src/api/client.ts:100-196]()*

---

## 3. CopilotKit Integration & AI Assistive Wrappers
ALwrity embeds CopilotKit (`@copilotkit/react-core`, `@copilotkit/react-ui`) to power conversational co-editing and contextual sidebar agents across studios. 
- Wrappers like `PlatformPersonaChat` [frontend/src/components/shared/CopilotKit/PlatformPersonaChat.tsx] and action registrars (`RegisterLinkedInActionsEnhanced.tsx`) inject application state into the Copilot context.
- Textarea components (`@copilotkit/react-textarea`) enable inline ghost-text generation and prompt expansion directly inside content editors.

*Sources: [frontend/package.json:8-11]()*

---

## 4. Shared UI Components & Shell Infrastructure
The frontend layout utilizes Material-UI (`@mui/material`) alongside modular widget components to maintain global system visibility:

- `UserBadge` [frontend/src/components/shared/UserBadge.tsx]: Renders tenant initials, subscription plan chips (`getPlanColor()`), system health bulbs, onboarding reset dialogs, and Clerk sign-out handlers.
- `AlertsBadge` [frontend/src/components/shared/AlertsBadge.tsx]: Aggregates real-time usage warnings, billing quotas, and background task failures (`getTasksNeedingIntervention`).
- `SystemStatusIndicator` [frontend/src/components/ContentPlanningDashboard/components/SystemStatusIndicator.tsx]: Periodically queries `/api/content-planning/monitoring/lightweight-stats` [frontend/src/components/shared/UserBadge.tsx:58] to display backend health status (healthy, warning, critical).
- `BackgroundJobManager` [frontend/src/components/shared/BackgroundJobManager.tsx]: Manages long-running asynchronous tasks (Bing data collection, comprehensive insights) with polling and cancellation controls.

*Sources: [frontend/src/components/shared/UserBadge.tsx:1-191](), [frontend/src/components/shared/AlertsBadge.tsx:1-184](), [frontend/src/components/ContentPlanningDashboard/components/SystemStatusIndicator.tsx:1-225](), [frontend/src/components/shared/BackgroundJobManager.tsx:1-221]()*

---

## 5. Landing, Pricing & Public Marketing Shell
Public-facing pages provide conversion funnels and product overviews before authentication:
- `Landing.tsx` [frontend/src/components/Landing/Landing.tsx]: Implements cinematic scroll animations with Framer Motion, dynamic text scrambling (`ScramblingText`), and feature showcases.
- Pricing Teaser Plans: Highlights feature tiers (`Free`, `Basic`, `Pro`, `Enterprise`) directly linked to Stripe checkout workflows.
- Navigation (`LandingNav.tsx`, `LandingFooter.tsx`): Manages hash-based deep links (`parseLandingHash`, `scrollToLandingSectionWithRetry` [frontend/src/components/Landing/Landing.tsx:42]) for seamless marketing navigation.

*Sources: [frontend/src/components/Landing/Landing.tsx:1-248]()*

---

# Page: Deployment & Operations

# Deployment & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [backend/Procfile](backend/Procfile)
- [backend/api/__init__.py](backend/api/__init__.py)
- [backend/gunicorn_config.py](backend/gunicorn_config.py)
- [backend/render-build.sh](backend/render-build.sh)
- [backend/requirements-podcast.txt](backend/requirements-podcast.txt)
- [backend/requirements.txt](backend/requirements.txt)
- [backend/services/blog_writer/research/exa_provider.py](backend/services/blog_writer/research/exa_provider.py)
- [backend/utils/stability_utils.py](backend/utils/stability_utils.py)
- [frontend/vercel.json](frontend/vercel.json)

</details>



## Purpose and Scope
This document specifies the deployment, build automation, container/server configurations, and operational tooling for ALwrity. It covers backend production deployment on Render via Gunicorn and Uvicorn (`backend/gunicorn_config.py` [backend/gunicorn_config.py:1-46](), `backend/Procfile` [backend/Procfile:1-2]()), conditional dependency splits for full vs. lean feature modes (`backend/render-build.sh` [backend/render-build.sh:1-43](), `backend/requirements.txt` [backend/requirements.txt:1-90](), `backend/requirements-podcast.txt` [backend/requirements-podcast.txt:1-82]()), frontend hosting on Vercel (`frontend/vercel.json` [frontend/vercel.json:1-17]()), and runtime operational validations (`backend/utils/stability_utils.py` [backend/utils/stability_utils.py:1-201]()).

---

## 1. Production Server Configuration & Gunicorn Bootstrap

ALwrity's backend server is orchestrated for production hosting environments (such as Render) using Gunicorn combined with Uvicorn worker threads. 

### Gunicorn Execution Parameters
The configuration in `backend/gunicorn_config.py` [backend/gunicorn_config.py:1-46]() establishes the operational boundaries for the WSGI/ASGI container:
- **Port Binding**: Binds dynamically to `0.0.0.0:$PORT`, defaulting to port `10000` (`backend/gunicorn_config.py:6` [backend/gunicorn_config.py:5-7]()).
- **Worker Class**: Utilizes `uvicorn.workers.UvicornWorker` to support FastAPI's asynchronous routing and Server-Sent Events (SSE) (`backend/gunicorn_config.py:9` [backend/gunicorn_config.py:8-10]()).
- **Concurrency**: Restricts worker count to `1` to accommodate memory constraints on hosting free tiers while managing heavy AI imports (`backend/gunicorn_config.py:12` [backend/gunicorn_config.py:11-13]()).
- **Timeouts**: Sets an extended timeout of `600` seconds to prevent request dropping during heavy neural model downloads or large multi-source research tasks (`backend/gunicorn_config.py:15` [backend/gunicorn_config.py:14-16]()).
- **App Preloading**: Disables app preloading (`preload_app = False`) to ensure network ports bind prior to memory-intensive AI package initializations (`backend/gunicorn_config.py:29` [backend/gunicorn_config.py:28-30]()).

The process entrypoint is defined via `backend/Procfile` [backend/Procfile:1-2](), which invokes the startup utility script in production mode:
```text
web: python start_alwrity_backend.py --production
```

```mermaid
graph TD
    A["RenderPlatform"] -->|Executes Procfile| B["backend/Procfile"]
    B -->|Invokes Startup| C["start_alwrity_backend.py"]
    C -->|Applies Config| D["backend/gunicorn_config.py"]
    D -->|Spawns Worker| E["uvicorn.workers.UvicornWorker"]
    E -->|Hosts FastAPI App| F["FastAPIInstance"]

    sub5["Sources: backend/Procfile:1-2, backend/gunicorn_config.py:1-47"]
    style sub5 fill:none,stroke:none
```
Sources: `backend/Procfile:1-2`, `backend/gunicorn_config.py:1-47`

---

## 2. Build Scripts & Conditional Feature Requirements

ALwrity supports modular deployments where heavy natural language processing (NLP) or media generation dependencies can be selectively omitted depending on platform constraints.

### Build Orchestration (`render-build.sh`)
The build script `backend/render-build.sh` [backend/render-build.sh:1-43]() inspects the environment variable `ALWRITY_ENABLED_FEATURES` to determine which requirements file to install:
1. **Full Mode (`all`)**: Installs the complete requirement stack from `requirements.txt` [backend/requirements.txt:1-90]() and downloads required spaCy and NLTK corpuses (`en_core_web_sm`, `punkt_tab`, `stopwords`, `averaged_perceptron_tagger`) (`backend/render-build.sh:15-22` [backend/render-build.sh:14-23]()).
2. **Podcast-Only Mode (`podcast`)**: Installs the lean dependency subset from `requirements-podcast.txt` [backend/requirements-podcast.txt:1-82](), avoiding heavy enterprise/SEO modules (`backend/render-build.sh:23-26` [backend/render-build.sh:23-27]()).
3. **Feature-Limited Mode**: Dynamically resolves `requirements-${ENABLED_FEATURES}.txt` or falls back to full requirements (`backend/render-build.sh:27-36` [backend/render-build.sh:27-37]()).

| Environment Mode (`ALWRITY_ENABLED_FEATURES`) | Requirements File | Included Heavy Packages / Models |
| :--- | :--- | :--- |
| `all` | `requirements.txt` | `sentence-transformers`, `spacy`, `nltk`, `moviepy`, `exa-py` |
| `podcast` | `requirements-podcast.txt` | `openai`, `google-genai`, `moviepy`, `gtts`, `pyttsx3` |
| Custom / Feature | `requirements-<feature>.txt` | Feature-scoped packages |

```mermaid
graph TD
    A["BuildTrigger"] -->|Runs Script| B["backend/render-build.sh"]
    B -->|Reads Env| C["ALWRITY_ENABLED_FEATURES"]
    C -->|Condition: all| D["requirements.txt & spaCy/NLTK"]
    C -->|Condition: podcast| E["requirements-podcast.txt"]
    C -->|Condition: custom| F["requirements-${ENABLED_FEATURES}.txt"]
    D --> G["BuildComplete"]
    E --> G
    F --> G

    sub6["Sources: backend/render-build.sh:1-43, backend/requirements.txt:1-91"]
    style sub6 fill:none,stroke:none
```
Sources: `backend/render-build.sh:1-43`, `backend/requirements.txt:1-91`, `backend/requirements-podcast.txt:1-83`

---

## 3. Frontend Deployment on Vercel

The React-based frontend application is structured for static hosting and edge routing via Vercel. 

### Vercel Configuration (`vercel.json`)
The configuration file `frontend/vercel.json` [frontend/vercel.json:1-17]() dictates the build and runtime routing behavior:
- **Install Command**: `npm install --legacy-peer-deps` (`frontend/vercel.json:5` [frontend/vercel.json:5]()).
- **Build Command**: `npm install --legacy-peer-deps && npm run build` (`frontend/vercel.json:3` [frontend/vercel.json:3]()).
- **Output Directory**: `build` (`frontend/vercel.json:4` [frontend/vercel.json:4]()).
- **Routing Rules**: Single-page application (SPA) routing fallback mapping all paths `/(.*)` to `/$1` (`frontend/vercel.json:6-11` [frontend/vercel.json:6-11]()).
- **Injected Environment Variables**: Sets default production targets such as `REACT_APP_ENVIRONMENT=production`, `REACT_APP_ENABLED_FEATURES=podcast`, and `REACT_APP_API_URL` pointing to the hosted backend instance (`frontend/vercel.json:12-16` [frontend/vercel.json:12-16]()).

Sources: `frontend/vercel.json:1-17`

---

## 4. Logging, Validation & Operational Utilities

To ensure stable operations during media generation, content ingestion, and API execution, backend utility classes enforce strict runtime checks and conditional module loading.

### Media & Input Validation
Validation layers in `backend/utils/stability_utils.py` [backend/utils/stability_utils.py:1-201]() provide validation for binary uploads and prompts:
- `ImageValidator.validate_image_file()`: Inspects MIME types and extensions (`.jpg`, `.jpeg`, `.png`, `.webp`) (`backend/utils/stability_utils.py:18-48` [backend/utils/stability_utils.py:18-48]()).
- `ImageValidator.analyze_image_content()`: Computes PIL image dimensions, modes, brightness, and color variance (`backend/utils/stability_utils.py:51-94` [backend/utils/stability_utils.py:50-94]()).
- `AudioValidator.validate_audio_file()`: Validates uploaded audio payloads (`.mp3`, `.wav`) (`backend/utils/stability_utils.py:130-160` [backend/utils/stability_utils.py:130-160]()).
- `PromptOptimizer.analyze_prompt()`: Performs text token and structure inspection (`backend/utils/stability_utils.py:188-201` [backend/utils/stability_utils.py:188-201]()).

### Conditional Router & Endpoint Registration
To optimize resource consumption in lean or feature-limited deployment modes, `backend/api/__init__.py` [backend/api/__init__.py:1-63]() conditionally imports heavy onboarding routes and dependencies (such as `exa_py`) only when `ALWRITY_ENABLED_FEATURES` resolves to full mode (`backend/api/__init__.py:10-15` [backend/api/__init__.py:10-16]()).

```mermaid
graph TD
    A["IncomingMediaRequest"] -->|Validates File| B["ImageValidator"]
    B -->|Checks Mime/Ext| C["validate_image_file"]
    B -->|Inspects Pixels| D["analyze_image_content"]
    A -->|Validates Audio| E["AudioValidator"]
    E -->|Checks Format| F["validate_audio_file"]
    A -->|Optimizes Text| G["PromptOptimizer"]
    G -->|Analyzes Prompt| H["analyze_prompt"]

    sub7["Sources: backend/utils/stability_utils.py:1-201"]
    style sub7 fill:none,stroke:none
```
Sources: `backend/utils/stability_utils.py:1-201`, `backend/api/__init__.py:1-63`

---

# Page: AI Gateway & Media Generation

# AI Gateway & Media Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/services/intelligence/sif_agents.py](backend/services/intelligence/sif_agents.py)
- [backend/services/intelligence/sif_singleton_cleanup.py](backend/services/intelligence/sif_singleton_cleanup.py)
- [backend/services/intelligence/txtai_service.py](backend/services/intelligence/txtai_service.py)
- [backend/services/llm_providers/huggingface_provider.py](backend/services/llm_providers/huggingface_provider.py)
- [backend/services/llm_providers/huggingface_provider_clean.py](backend/services/llm_providers/huggingface_provider_clean.py)
- [backend/services/llm_providers/main_text_generation.py](backend/services/llm_providers/main_text_generation.py)
- [backend/services/llm_providers/routing_policy.py](backend/services/llm_providers/routing_policy.py)
- [backend/services/llm_providers/tenant_provider_config.py](backend/services/llm_providers/tenant_provider_config.py)
- [backend/services/product_marketing/personalization_service.py](backend/services/product_marketing/personalization_service.py)
- [backend/tests/test_sif_singleton_cleanup.py](backend/tests/test_sif_singleton_cleanup.py)
- [backend/utils/logger_utils.py](backend/utils/logger_utils.py)
- [frontend/src/services/contentPlanningOrchestrator.ts](frontend/src/services/contentPlanningOrchestrator.ts)

</details>



## Purpose and Scope

The AI Gateway & Media Generation module abstracts all Large Language Model (LLM), image, video, and audio generation across multiple external AI providers (such as Google Gemini, Hugging Face Inference Providers, and Wavespeed). It handles tenant-specific provider configuration, fallback sequences, structured JSON validation, and error classification. 

This is a **parent page**. Detailed technical implementations are delegated to the following child pages:
- [Text Generation & Provider Routing](#3.1) — Covers `llm_text_gen`, provider integrations, tenant configuration, routing policies, and circuit breakers.
- [Image Generation & Image Studio](#3.2) — Covers image providers, studios, transformations, and the asset library.
- [Video, Audio & Dubbing Pipelines](#3.3) — Covers Wavespeed media generation, video handlers, translation/dubbing services, and storage paths.

---

### Architecture Overview: Gateway to Code Entities

The diagram below maps high-level user content requests ("Natural Language Space") to the corresponding backend routing and provider code entities ("Code Entity Space").

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TextContentGeneration"]
        B["ImagePhotoshootRequest"]
        C["VideoSpeechGeneration"]
    end

    subgraph "CodeEntitySpace"
        D["llm_text_gen\nbackend/services/llm_providers/main_text_generation.py"]
        E["TenantProviderConfigResolver\nbackend/services/llm_providers/tenant_provider_config.py"]
        F["huggingface_text_response\nbackend/services/llm_providers/huggingface_provider.py"]
        G["RoutingPolicy\nbackend/services/llm_providers/routing_policy.py"]
    end

    A --> D
    D --> E
    E --> G
    D --> F

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Natural Language requests mapped to ALwrity AI gateway code entities.*

Sources: `backend/services/llm_providers/main_text_generation.py:40-150` [backend/services/llm_providers/main_text_generation.py:40-150](), `backend/services/llm_providers/tenant_provider_config.py:20-86` [backend/services/llm_providers/tenant_provider_config.py:20-86](), `backend/services/llm_providers/huggingface_provider.py:168-195` [backend/services/llm_providers/huggingface_provider.py:168-195](), `backend/services/llm_providers/routing_policy.py:1-30` [backend/services/llm_providers/routing_policy.py:1-30]().

---

## 3.1 Text Generation & Provider Routing

The text generation gateway coordinates prompt execution, model parameter configuration (temperature, max tokens, top-p), and multi-provider fallbacks. The primary entrypoint function `llm_text_gen` inspects environment variables (`GPT_PROVIDER`, `TEXTGEN_AI_MODELS`) or invokes the tenant provider configuration resolver to select the appropriate model and upstream API [backend/services/llm_providers/main_text_generation.py:40-145]().

For deep dives into model mappings, structured JSON schemas, retry logic, and strict-mode circuit breakers, see **[Text Generation & Provider Routing](#3.1)**.

Sources: `backend/services/llm_providers/main_text_generation.py:40-157` [backend/services/llm_providers/main_text_generation.py:40-157](), `backend/services/llm_providers/huggingface_provider.py:163-195` [backend/services/llm_providers/huggingface_provider.py:163-195]().

---

## 3.2 Image Generation & Image Studio

Image generation leverages dedicated provider integrations (such as Stability, Wavespeed, and FLUX variants) to support workflows like product photoshoots, image editing, upscaling, face swapping, and visual style transformations. The personalization service (`PersonalizationService`) bridges onboarding user data and brand colors to automatically supply default prompt knobs for studio requests [backend/services/product_marketing/personalization_service.py:109-136]().

For detailed service structures, route handlers, and asset library management, see **[Image Generation & Image Studio](#3.2)**.

Sources: `backend/services/product_marketing/personalization_service.py:109-151` [backend/services/product_marketing/personalization_service.py:109-151](), `backend/services/llm_providers/tenant_provider_config.py:51-60` [backend/services/llm_providers/tenant_provider_config.py:51-60]().

---

## 3.3 Video, Audio & Dubbing Pipelines

Multimedia rendering handles speech generation, avatar video creation, translation, and audio dubbing. These handlers rely on Wavespeed and Hugging Face pipelines (such as `tencent/HunyuanVideo` or `minimax-speech-02-hd`) configured through the provider resolver to output high-resolution media artifacts [backend/services/llm_providers/tenant_provider_config.py:56-59]().

For background rendering queues, file storage structures, and studio handlers, see **[Video, Audio & Dubbing Pipelines](#3.3)**.

Sources: `backend/services/llm_providers/tenant_provider_config.py:56-59` [backend/services/llm_providers/tenant_provider_config.py:56-59]().

---

## Provider Abstraction & Multi-Tenant Resolution

The AI Gateway decouples business logic from specific API credentials through `TenantProviderConfigResolver` [backend/services/llm_providers/tenant_provider_config.py:20-24](). When a generation task is invoked, the resolver queries tenant-specific API keys stored in the database, falling back to global environment defaults if no tenant key is found [backend/services/llm_providers/tenant_provider_config.py:88-99]().

```mermaid
graph TD
    subgraph "ResolutionProcess"
        H["resolve(modality, user_id)\nbackend/services/llm_providers/tenant_provider_config.py"]
        I["_get_tenant_key_from_db"]
        J["_get_key_from_env"]
        K["TenantProviderConfig"]
    end

    H --> I
    I -->|Found| K
    I -->|Not Found| J
    J --> K

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Tenant provider configuration resolution flow.*

Sources: `backend/services/llm_providers/tenant_provider_config.py:61-100` [backend/services/llm_providers/tenant_provider_config.py:61-100]().

---

# Page: Text Generation & Provider Routing

# Text Generation & Provider Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/facebook_writer/routers/facebook_router.py](backend/api/facebook_writer/routers/facebook_router.py)
- [backend/api/onboarding_utils/endpoints_core.py](backend/api/onboarding_utils/endpoints_core.py)
- [backend/api/onboarding_utils/onboarding_completion_service.py](backend/api/onboarding_utils/onboarding_completion_service.py)
- [backend/api/onboarding_utils/step4_persona_routes.py](backend/api/onboarding_utils/step4_persona_routes.py)
- [backend/regression_onboarding_completion_service.py](backend/regression_onboarding_completion_service.py)
- [backend/services/comprehensive_user_data_cache_service.py](backend/services/comprehensive_user_data_cache_service.py)
- [backend/services/integrations/wordpress_oauth_content.py](backend/services/integrations/wordpress_oauth_content.py)
- [backend/services/integrations/wordpress_publisher.py](backend/services/integrations/wordpress_publisher.py)
- [backend/services/intelligence/sif_agents.py](backend/services/intelligence/sif_agents.py)
- [backend/services/intelligence/sif_singleton_cleanup.py](backend/services/intelligence/sif_singleton_cleanup.py)
- [backend/services/intelligence/txtai_service.py](backend/services/intelligence/txtai_service.py)
- [backend/services/llm_providers/gemini_provider.py](backend/services/llm_providers/gemini_provider.py)
- [backend/services/llm_providers/huggingface_provider.py](backend/services/llm_providers/huggingface_provider.py)
- [backend/services/llm_providers/huggingface_provider_clean.py](backend/services/llm_providers/huggingface_provider_clean.py)
- [backend/services/llm_providers/main_text_generation.py](backend/services/llm_providers/main_text_generation.py)
- [backend/services/llm_providers/main_text_generation_clean.py](backend/services/llm_providers/main_text_generation_clean.py)
- [backend/services/llm_providers/routing_policy.py](backend/services/llm_providers/routing_policy.py)
- [backend/services/llm_providers/tenant_provider_config.py](backend/services/llm_providers/tenant_provider_config.py)
- [backend/services/llm_providers/textgen_utils/__init__.py](backend/services/llm_providers/textgen_utils/__init__.py)
- [backend/services/llm_providers/textgen_utils/api_key_utils.py](backend/services/llm_providers/textgen_utils/api_key_utils.py)
- [backend/services/llm_providers/textgen_utils/llm_text_generator.py](backend/services/llm_providers/textgen_utils/llm_text_generator.py)
- [backend/services/llm_providers/textgen_utils/model_utils.py](backend/services/llm_providers/textgen_utils/model_utils.py)
- [backend/services/llm_providers/textgen_utils/provider_utils.py](backend/services/llm_providers/textgen_utils/provider_utils.py)
- [backend/services/product_marketing/personalization_service.py](backend/services/product_marketing/personalization_service.py)
- [backend/tests/test_sif_singleton_cleanup.py](backend/tests/test_sif_singleton_cleanup.py)
- [backend/utils/logger_utils.py](backend/utils/logger_utils.py)
- [frontend/public/favicon.ico](frontend/public/favicon.ico)
- [frontend/src/components/OnboardingWizard/common/WizardNavigation.tsx](frontend/src/components/OnboardingWizard/common/WizardNavigation.tsx)
- [frontend/src/hooks/usePersonaPolling.ts](frontend/src/hooks/usePersonaPolling.ts)
- [frontend/src/services/contentPlanningOrchestrator.ts](frontend/src/services/contentPlanningOrchestrator.ts)

</details>



The Text Generation & Provider Routing gateway abstracts Large Language Model (LLM) interactions across multiple AI providers (Google Gemini, Hugging Face Inference Providers, and Wavespeed). It handles tenant-aware provider configuration, model routing policies, structured JSON responses, and fault-tolerant retry logic with circuit-breaker mechanics.

---

## 1. Core Text Generation Pipeline & `llm_text_gen`

The central entry point for text generation in ALwrity is `llm_text_gen`, located in `backend/services/llm_providers/main_text_generation.py` [backend/services/llm_providers/main_text_generation.py:40-50]() and mirrored in `backend/services/llm_providers/textgen_utils/llm_text_generator.py` [backend/services/llm_providers/textgen_utils/llm_text_generator.py:30-38](). It coordinates prompt ingestion, parameter normalization (such as `temperature`, `max_tokens`, and `top_p`), tenant resolution, and routing policy enforcement.

### Parameter Configuration & Routing Selection
When `llm_text_gen` is invoked, it evaluates environment variables (`GPT_PROVIDER`, `TEXTGEN_AI_MODELS`), explicit preferred providers, or falls back to the tenant-level configuration resolver `tenant_provider_config_resolver` [backend/services/llm_providers/main_text_generation.py:89-145]().

```mermaid
graph TD
    A["NaturalLanguagePrompt"] --> B["llm_text_gen(prompt, user_id, preferred_provider)"]
    B --> C["tenant_provider_config_resolver.resolve()"]
    C --> D{"ProviderSelection"}
    D -->|"google/gemini"| E["gemini_text_response()"]
    D -->|"huggingface/hf"| F["huggingface_text_response()"]
    D -->|"wavespeed/wave"| G["WavespeedTextModel"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bfb,stroke:#333,stroke-width:2px
    style F fill:#bfb,stroke:#333,stroke-width:2px
    style G fill:#bfb,stroke:#333,stroke-width:2px
```

*Sources: [backend/services/llm_providers/main_text_generation.py:40-145](), [backend/services/llm_providers/textgen_utils/llm_text_generator.py:30-93]()*

---

## 2. Provider Abstractions: Gemini, Hugging Face & Wavespeed

ALwrity wraps provider-specific SDKs into uniform interfaces supporting both raw text generation and structured JSON validation schemas.

### Google Gemini Provider
The Gemini integration uses Google's `genai` SDK (`google.genai`) [backend/services/llm_providers/gemini_provider.py:61-62]() to manage text responses and structured schema parsing.
*   **Key Functions**: `gemini_text_response()` [backend/services/llm_providers/gemini_provider.py:134]() and `gemini_structured_json_response()` (not shown fully, but paired in module imports).
*   **API Key Management**: Validates that keys start with the `AIza` prefix via `get_gemini_api_key()` [backend/services/llm_providers/gemini_provider.py:97-111]().

### Hugging Face Inference Providers API
The Hugging Face provider module utilizes the OpenAI-compatible responses API (`openai.OpenAI`) to access high-performance open-source models via Cerebras or Groq endpoints [backend/services/llm_providers/huggingface_provider.py:4-95]().
*   **Key Functions**: `huggingface_text_response()` [backend/services/llm_providers/huggingface_provider.py:168]() and `huggingface_structured_json_response()`.
*   **API Key Management**: Validates that tokens start with the `hf_` prefix via `get_huggingface_api_key()` [backend/services/llm_providers/huggingface_provider.py:147-161]().
*   **Model Variant Mapping**: Short model identifiers (e.g., `gpt-oss`, `mistral`, `llama-70b`) are mapped via `HF_MODEL_MAPPING` to full Inference Provider paths [backend/services/llm_providers/main_text_generation.py:21-30]().

| Provider Name | Default Model | SDK Dependency | Key Prefix |
| :--- | :--- | :--- | :--- |
| **Google Gemini** | `gemini-2.0-flash-001` | `google-genai` | `AIza` |
| **Hugging Face** | `openai/gpt-oss-120b:cerebras` | `openai` (Responses API) | `hf_` |
| **Wavespeed** | `openai/gpt-oss-120b` | Custom REST / Client | N/A |

*Sources: [backend/services/llm_providers/gemini_provider.py:61-187](), [backend/services/llm_providers/huggingface_provider.py:84-176](), [backend/services/llm_providers/main_text_generation.py:21-37]()*

---

## 3. Tenant Provider Configuration & Routing Policy

Multi-tenancy support is built directly into the text generation pipeline. The `tenant_provider_config_resolver` queries tenant-specific preferences and permissions before dispatching execution to a target provider [backend/services/llm_providers/main_text_generation.py:134-145]().

```mermaid
graph TD
    A["TenantRequest(user_id)"] --> B["tenant_provider_config_resolver.resolve()"]
    B --> C["CheckTenantSubscription()"]
    C --> D["EvaluateModelPolicy()"]
    D --> E{"SelectedProvider"}
    E -->|"Google"| F["ExecuteGeminiPipeline"]
    E -->|"HuggingFace"| G["ExecuteHFPipeline"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bfb,stroke:#333,stroke-width:2px
```

*   **Flow Typing**: Workflows tag requests via `flow_type` (e.g., `'sif_agent'`, `'premium_tool'`) to enforce cost ceilings and model tiering [backend/services/llm_providers/main_text_generation.py:61-72]().
*   **API Key Injection**: The pipeline resolves user-specific or environment-level keys dynamically and injects them into process environments (`GEMINI_API_KEY`, `HF_TOKEN`) right before execution [backend/services/llm_providers/textgen_utils/llm_text_generator.py:122-140]().

*Sources: [backend/services/llm_providers/main_text_generation.py:134-145](), [backend/services/llm_providers/textgen_utils/llm_text_generator.py:75-140]()*

---

## 4. Error Handling, Strict Mode & Circuit Breakers

To guarantee high availability and prevent cascading failures during third-party API outages, ALwrity implements robust retry logic and error classification using `tenacity` [backend/services/llm_providers/huggingface_provider.py:77-83]().

### Retryable vs. Non-Retryable Errors
Providers distinguish between transient errors (network timeouts, rate limits) and terminal errors (invalid tokens, depleted billing, 404 not found).

```mermaid
graph TD
    A["APIExceptionCaught"] --> B{"IsNonRetryableError?"}
    B -->|"Yes: 401, 403, 402, 404"| C["AbortImmediately()"]
    B -->|"No: Timeout, 5xx, RateLimit"| D["TenacityExponentialBackoff"]
    D --> E["TryFallbackModelVariant()"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ff9,stroke:#333,stroke-width:2px
    style C fill:#fbb,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bfb,stroke:#333,stroke-width:2px
```

*   **Hugging Face Error Filter**: `_is_non_retryable_hf_error` intercepts `NotFoundError`, HTTP 402 (credits depleted), HTTP 401 (unauthorized), and HTTP 403 (forbidden) to avoid wasting rate-limit quotas on deterministic failures [backend/services/llm_providers/huggingface_provider.py:127-141]().
*   **Gemini Error Filter**: `_is_non_retryable_gemini_error` bypasses retries on `resource_exhausted`, `quota_exceeded`, `free_tier` limits, and `authentication` failures [backend/services/llm_providers/gemini_provider.py:113-124]().
*   **Fallback Model Sequences**: When a specific Hugging Face model fails, `_fallback_model_sequence` steps through candidate model variants and fallbacks automatically [backend/services/llm_providers/huggingface_provider.py:114-125]().

*Sources: [backend/services/llm_providers/huggingface_provider.py:127-145](), [backend/services/llm_providers/gemini_provider.py:113-128]()*

---

# Page: Image Generation & Image Studio

# Image Generation & Image Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/content_assets/__init__.py](backend/api/content_assets/__init__.py)
- [backend/api/linkedin_image_generation.py](backend/api/linkedin_image_generation.py)
- [backend/routers/image_studio/__init__.py](backend/routers/image_studio/__init__.py)
- [backend/routers/image_studio/compress.py](backend/routers/image_studio/compress.py)
- [backend/routers/image_studio/convert.py](backend/routers/image_studio/convert.py)
- [backend/routers/image_studio/create.py](backend/routers/image_studio/create.py)
- [backend/routers/image_studio/deps.py](backend/routers/image_studio/deps.py)
- [backend/routers/image_studio/edit.py](backend/routers/image_studio/edit.py)
- [backend/routers/image_studio/face_swap.py](backend/routers/image_studio/face_swap.py)
- [backend/routers/image_studio/models.py](backend/routers/image_studio/models.py)
- [backend/routers/image_studio/save.py](backend/routers/image_studio/save.py)
- [backend/routers/image_studio/transform.py](backend/routers/image_studio/transform.py)
- [backend/services/content_asset_service.py](backend/services/content_asset_service.py)
- [backend/services/image_studio/control_service.py](backend/services/image_studio/control_service.py)
- [backend/services/image_studio/create_service.py](backend/services/image_studio/create_service.py)
- [backend/services/image_studio/edit_service.py](backend/services/image_studio/edit_service.py)
- [backend/services/image_studio/social_optimizer_service.py](backend/services/image_studio/social_optimizer_service.py)
- [backend/services/image_studio/templates.py](backend/services/image_studio/templates.py)
- [backend/services/image_studio/upscale_service.py](backend/services/image_studio/upscale_service.py)
- [backend/services/llm_providers/image_generation/__init__.py](backend/services/llm_providers/image_generation/__init__.py)
- [backend/services/llm_providers/image_generation/edit.py](backend/services/llm_providers/image_generation/edit.py)
- [backend/services/llm_providers/image_generation/face_swap.py](backend/services/llm_providers/image_generation/face_swap.py)
- [backend/services/llm_providers/image_generation/helpers.py](backend/services/llm_providers/image_generation/helpers.py)
- [frontend/src/components/ImageStudio/CreateStudio.tsx](frontend/src/components/ImageStudio/CreateStudio.tsx)
- [frontend/src/components/LinkedInWriter/__tests__/linkedInImageService.test.ts](frontend/src/components/LinkedInWriter/__tests__/linkedInImageService.test.ts)
- [frontend/src/components/LinkedInWriter/components/LinkedInSelectionImageModal.tsx](frontend/src/components/LinkedInWriter/components/LinkedInSelectionImageModal.tsx)
- [frontend/src/components/LinkedInWriter/hooks/useLinkedInSelectionImage.ts](frontend/src/components/LinkedInWriter/hooks/useLinkedInSelectionImage.ts)
- [frontend/src/components/shared/ImageGenerationModal.tsx](frontend/src/components/shared/ImageGenerationModal.tsx)
- [frontend/src/components/shared/ImageGenerationModal.types.ts](frontend/src/components/shared/ImageGenerationModal.types.ts)
- [frontend/src/components/shared/ImageGenerationPresets.tsx](frontend/src/components/shared/ImageGenerationPresets.tsx)
- [frontend/src/hooks/useImageStudio.ts](frontend/src/hooks/useImageStudio.ts)
- [frontend/src/services/linkedInImageService.ts](frontend/src/services/linkedInImageService.ts)

</details>



## Purpose and Scope

This page documents the image generation and Image Studio subsystem within ALwrity. It covers the multi-provider abstraction layer for image generation, the modular FastAPI routing architecture under `/api/image-studio`, specialized pipeline integrations such as LinkedIn image generation, and the asset library management subsystem for persisting and serving generated assets.

---

## 1. Image Generation Providers & Cost/Validation Helpers

ALwrity abstracts image creation across multiple upstream providers (e.g., Stability AI, Wavespeed, Gemini, OpenAI, and HuggingFace). Before any generation operation executes, pre-flight validation checks user subscription allowances, pricing limits, and token budgets via shared helper modules located in `backend/services/llm_providers/image_generation/helpers.py` [backend/services/llm_providers/image_generation/helpers.py:1-45]().

The helper functions enforce billing governance and log API usage statistics per tenant:
- `_validate_image_operation(...)`: Performs pre-flight credit checks using `PricingService` and `validate_image_generation_operations` before dispatching requests to external image providers [backend/services/llm_providers/image_generation/helpers.py:12-45]().
- `_track_image_operation_usage(...)`: Records API usage logs, updates usage summary tables, and computes precise costs mapped to `APIProvider` enums [backend/services/llm_providers/image_generation/helpers.py:47-165]().

### Natural Language Space to Code Entity Space: Image Generation Flow

```mermaid
graph TD
    sub5[""Natural Language Request""] -->|"User prompt & style choices"| sub4[""LinkedIn / Studio Router API""]
    sub4 -->|"Calls validation helper"| sub1[""_validate_image_operation()""]
    sub1 -->|"Queries PricingService"| sub2[""PricingService & preflight_validator""]
    sub2 -->|"Validation Passed"| sub3[""LinkedInImageGenerator.generate_image()""]
    sub3 -->|"Tracks usage post-gen"| sub6[""_track_image_operation_usage()""]
    sub6 -->|"Writes logs & stats"| sub7[""UsageSummary & APIUsageLog""]

    style sub5 fill:none,stroke:#000,stroke-width:2px
    style sub4 fill:none,stroke:#000,stroke-width:2px
    style sub1 fill:none,stroke:#000,stroke-width:2px
    style sub2 fill:none,stroke:#000,stroke-width:2px
    style sub3 fill:none,stroke:#000,stroke-width:2px
    style sub6 fill:none,stroke:#000,stroke-width:2px
    style sub7 fill:none,stroke:#000,stroke-width:2px
```

*Sources:* `backend/services/llm_providers/image_generation/helpers.py` [backend/services/llm_providers/image_generation/helpers.py:1-165](), `backend/api/linkedin_image_generation.py` [backend/api/linkedin_image_generation.py:98-176]()

---

## 2. Image Studio Modular Architecture & Routers

The Image Studio backend is structured as a modular FastAPI router package mounted at `/api/image-studio` [backend/routers/image_studio/__init__.py:1-34](). It delegates core media operations to specialized service managers like `ImageStudioManager`.

### Sub-Router Modules

| Router File | Path Prefix / Tag | Role & Capabilities |
| --- | --- | --- |
| `backend/routers/image_studio/__init__.py` | `/api/image-studio` | Aggregates all sub-routers into a unified FastAPI router instance [backend/routers/image_studio/__init__.py:20-33]() |
| `backend/routers/image_studio/create.py` | `/api/image-studio/create` | Text-to-image creation using studio templates and persona settings |
| `backend/routers/image_studio/edit.py` | `/api/image-studio/edit` | Inpainting, outpainting, background removal, and regional editing |
| `backend/routers/image_studio/upscale.py` | `/api/image-studio/upscale` | Resolution enhancement and super-resolution models |
| `backend/routers/image_studio/face_swap.py` | `/api/image-studio/face_swap` | Multi-face replacement and alignment |
| `backend/routers/image_studio/transform.py` | `/api/image-studio/transform` | Image-to-video (WAN 2.5), talking avatars (InfiniteTalk), and cost estimation [backend/routers/image_studio/transform.py:1-114]() |
| `backend/routers/image_studio/social.py` | `/api/image-studio/social` | Platform-specific framing and optimization for social media |
| `backend/routers/image_studio/compress.py` | `/api/image-studio/compress` | Size reduction, format compression, and quality adjustment |
| `backend/routers/image_studio/convert.py` | `/api/image-studio/convert` | Color space conversion and format migration |
| `backend/routers/image_studio/save.py` | `/api/image-studio/save` | Asset library persistence and export |
| `backend/routers/image_studio/health.py` | `/api/image-studio/health` | Subsystem health checks and provider status |

### Image Studio Manager & Transform Pipeline

Transform operations (such as converting images to video or generating talking avatars) are coordinated through `ImageStudioManager` within `backend/routers/transform.py` [backend/routers/image_studio/transform.py:21-91](). Path traversal protections are strictly enforced when serving generated video outputs [backend/routers/image_studio/transform.py:116-158]().

```mermaid
graph TD
    sub1[""Client POST /transform/image-to-video""] -->|"Request Model"| sub2[""transform_image_to_video()""]
    sub2 -->|"Requires User ID"| sub3[""_require_user_id()""]
    sub2 -->|"Instantiates Request"| sub4[""TransformImageToVideoRequest""]
    sub4 -->|"Delegates execution"| sub5[""ImageStudioManager.transform_image_to_video()""]
    sub5 -->|"Returns video payload & cost"| sub6[""TransformVideoResponse""]
    sub7[""Client GET /videos/{user_id}/{filename}""] -->|"Validates query token"| sub8[""serve_transform_video()""]
    sub8 -->|"Path Traversal Check"| sub9[""FileResponse (MP4)""]

    style sub1 fill:none,stroke:#000,stroke-width:2px
    style sub2 fill:none,stroke:#000,stroke-width:2px
    style sub3 fill:none,stroke:#000,stroke-width:2px
    style sub4 fill:none,stroke:#000,stroke-width:2px
    style sub5 fill:none,stroke:#000,stroke-width:2px
    style sub6 fill:none,stroke:#000,stroke-width:2px
    style sub7 fill:none,stroke:#000,stroke-width:2px
    style sub8 fill:none,stroke:#000,stroke-width:2px
    style sub9 fill:none,stroke:#000,stroke-width:2px
```

*Sources:* `backend/routers/image_studio/__init__.py` [backend/routers/image_studio/__init__.py:1-34](), `backend/routers/image_studio/transform.py` [backend/routers/image_studio/transform.py:1-158]()

---

## 3. Specialized Image Pipelines: LinkedIn Integration

The LinkedIn writer includes specialized image generation modals, prompt builders, and API routers.

### Key Components & Data Flow
1. **Frontend Hook (`useLinkedInSelectionImage`)**: Manages modal state, selected text snippets, blob URL cleanup, and generation triggers [frontend/src/components/LinkedInWriter/hooks/useLinkedInSelectionImage.ts:1-121]().
2. **Frontend Service (`linkedInImageService.ts`)**: Builds seed prompts (`buildPromptFromSelection`), maps aspect ratios (`mapAspectRatioToLinkedIn`), and communicates with backend endpoints (`generateLinkedInImage`) [frontend/src/services/linkedInImageService.ts:1-108]().
3. **Frontend Modal (`LinkedInSelectionImageModal.tsx`)**: Wraps the shared `ImageGenerationModal` with LinkedIn-specific presets (`LINKEDIN_PRESETS`), theme configuration (`LINKEDIN_THEME`), and preview dialogs [frontend/src/components/LinkedInWriter/components/LinkedInSelectionImageModal.tsx:1-151]().
4. **Backend Router (`backend/api/linkedin_image_generation.py`)**: Exposes endpoints `/api/linkedin/generate-image-prompts`, `/api/linkedin/generate-image`, and `/api/linkedin/edit-image`, utilizing `LinkedInImageGenerator` and `LinkedInImageStorage` [backend/api/linkedin_image_generation.py:1-182]().

*Sources:* `backend/api/linkedin_image_generation.py` [backend/api/linkedin_image_generation.py:1-182](), `frontend/src/components/LinkedInWriter/components/LinkedInSelectionImageModal.tsx` [frontend/src/components/LinkedInWriter/components/LinkedInSelectionImageModal.tsx:1-151](), `frontend/src/components/LinkedInWriter/hooks/useLinkedInSelectionImage.ts` [frontend/src/components/LinkedInWriter/hooks/useLinkedInSelectionImage.ts:1-121](), `frontend/src/services/linkedInImageService.ts` [frontend/src/services/linkedInImageService.ts:1-108]()

---

## 4. Asset Library & Storage

Generated assets across Image Studio, LinkedIn Studio, and blog writing are indexed and stored through content asset services:
- **`backend/services/content_asset_service.py`**: Handles asset metadata persistence, tagging, storage path resolution, and retrieval for authenticated tenants.
- **`backend/api/content_assets/__init__.py`**: Provides CRUD endpoints for browsing, previewing, and deleting media assets stored in workspace directories.

*Sources:* `backend/services/content_asset_service.py` [backend/services/content_asset_service.py:1](), `backend/api/content_assets/__init__.py` [backend/api/content_assets/__init__.py:1]()

---

# Page: Video, Audio & Dubbing Pipelines

# Video, Audio & Dubbing Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/linkedin_video_generation.py](backend/api/linkedin_video_generation.py)
- [backend/api/podcast/constants.py](backend/api/podcast/constants.py)
- [backend/api/podcast/handlers/audio.py](backend/api/podcast/handlers/audio.py)
- [backend/api/podcast/handlers/video.py](backend/api/podcast/handlers/video.py)
- [backend/api/podcast/utils.py](backend/api/podcast/utils.py)
- [backend/api/video_studio/handlers/avatar.py](backend/api/video_studio/handlers/avatar.py)
- [backend/api/video_studio/task_manager.py](backend/api/video_studio/task_manager.py)
- [backend/migrate_schema.py](backend/migrate_schema.py)
- [backend/scripts/migrate_video_studio_uploads_to_workspace.py](backend/scripts/migrate_video_studio_uploads_to_workspace.py)
- [backend/services/linkedin/video_generation/linkedin_video_generator.py](backend/services/linkedin/video_generation/linkedin_video_generator.py)
- [backend/services/linkedin/video_generation/linkedin_video_prompt_builder.py](backend/services/linkedin/video_generation/linkedin_video_prompt_builder.py)
- [backend/services/linkedin/video_generation/tasks.py](backend/services/linkedin/video_generation/tasks.py)
- [backend/services/llm_providers/main_audio_generation.py](backend/services/llm_providers/main_audio_generation.py)
- [backend/services/llm_providers/main_video_generation.py](backend/services/llm_providers/main_video_generation.py)
- [backend/services/podcast/video_combination_service.py](backend/services/podcast/video_combination_service.py)
- [backend/services/scheduler/__init__.py](backend/services/scheduler/__init__.py)
- [backend/services/wavespeed/client.py](backend/services/wavespeed/client.py)
- [backend/services/wavespeed/generators/speech.py](backend/services/wavespeed/generators/speech.py)
- [backend/services/wavespeed/generators/video/generation.py](backend/services/wavespeed/generators/video/generation.py)
- [backend/utils/error_normalization.py](backend/utils/error_normalization.py)
- [backend/utils/media_utils.py](backend/utils/media_utils.py)
- [backend/utils/storage_paths.py](backend/utils/storage_paths.py)
- [frontend/src/components/LinkedInWriter/__tests__/linkedInVideoService.test.ts](frontend/src/components/LinkedInWriter/__tests__/linkedInVideoService.test.ts)
- [frontend/src/components/LinkedInWriter/components/LinkedInSelectionVideoModal.tsx](frontend/src/components/LinkedInWriter/components/LinkedInSelectionVideoModal.tsx)
- [frontend/src/components/LinkedInWriter/hooks/useLinkedInSelectionVideo.ts](frontend/src/components/LinkedInWriter/hooks/useLinkedInSelectionVideo.ts)
- [frontend/src/components/PodcastMaker/FactCard.tsx](frontend/src/components/PodcastMaker/FactCard.tsx)
- [frontend/src/components/PodcastMaker/RenderQueue/VideoRegenerateModal.tsx](frontend/src/components/PodcastMaker/RenderQueue/VideoRegenerateModal.tsx)
- [frontend/src/components/PodcastMaker/ScriptEditor/AudioRegenerateModal.tsx](frontend/src/components/PodcastMaker/ScriptEditor/AudioRegenerateModal.tsx)
- [frontend/src/components/PodcastMaker/ui/PrimaryButton.tsx](frontend/src/components/PodcastMaker/ui/PrimaryButton.tsx)
- [frontend/src/components/billing/CompactBillingDashboard/components/UsageLimitRings.tsx](frontend/src/components/billing/CompactBillingDashboard/components/UsageLimitRings.tsx)
- [frontend/src/components/shared/TextToSpeechButton.tsx](frontend/src/components/shared/TextToSpeechButton.tsx)
- [frontend/src/components/shared/VideoGenerationModal.tsx](frontend/src/components/shared/VideoGenerationModal.tsx)
- [frontend/src/components/shared/VideoGenerationModal.types.ts](frontend/src/components/shared/VideoGenerationModal.types.ts)
- [frontend/src/components/shared/VideoGenerationPresets.tsx](frontend/src/components/shared/VideoGenerationPresets.tsx)
- [frontend/src/services/linkedInVideoService.ts](frontend/src/services/linkedInVideoService.ts)

</details>



This page details the implementation of the media generation, video studio handlers, speech synthesis, dubbing services, storage paths, and media resolution utilities across the ALwrity platform. The media pipeline integrates external AI providers (such as WaveSpeed and Minimax) with localized tenant workspaces to deliver text-to-video, image-to-video, speech generation, and talking head avatar animations.

---

## 1. WaveSpeed Media & Generation Services

ALwrity abstracts media generation through dedicated provider wrappers located under `backend/services/wavespeed/`. These services handle payload formatting, error handling, rate limiting, and synchronization modes.

### Speech Generation (`SpeechGenerator`)
The `SpeechGenerator` class in `backend/services/wavespeed/generators/speech.py` interfaces with the Minimax Speech 02 HD model via WaveSpeed [backend/services/wavespeed/generators/speech.py:17-70](). It validates parameters like speed, volume, pitch, and emotion mapping before dispatching HTTP POST requests [backend/services/wavespeed/generators/speech.py:73-120]().

*   **Key Parameters**: Supports `text`, `voice_id`, `custom_voice_id` (for cloned voices), `speed` (0.5–2.0), `volume` (0.1–10.0), `pitch` (-12 to 12), and emotion normalization [backend/services/wavespeed/generators/speech.py:39-65]().
*   **Retry Logic**: Implements exponential backoff for transient connection and timeout exceptions (`ConnectTimeout`, `ConnectionError`) [backend/services/wavespeed/generators/speech.py:150-170]().

### Video Generation (`VideoGeneration`)
The `VideoGeneration` class in `backend/services/wavespeed/generators/video/generation.py` extends `VideoBase` to handle text-to-video (e.g., WAN 2.5) and image-to-video tasks [backend/services/wavespeed/generators/video/generation.py:15-20]().
*   **Submission & Polling**: `submit_text_to_video()` and `submit_image_to_video()` send payloads to WaveSpeed endpoints and extract prediction IDs for asynchronous job tracking [backend/services/wavespeed/generators/video/generation.py:23-118]().
*   **Credit Validation**: Intercepts insufficient credit error responses from WaveSpeed and raises structured HTTP 429 exceptions with top-up metadata [backend/services/wavespeed/generators/video/generation.py:40-46, 92-97]().

```mermaid
graph TD
    "UserRequest" --> [SpeechGenerator]
    "UserRequest" --> [VideoGeneration]
    [SpeechGenerator] -->|"POST /minimax/speech-02-hd"| WaveSpeedAPI["WaveSpeed API"]
    [VideoGeneration] -->|"POST /alibaba/wan-2.5/text-to-video"| WaveSpeedAPI
    WaveSpeedAPI -->|"Audio Bytes / Prediction ID"| ResultHandler["Response & Usage Tracker"]

    classDef default stroke:#000,fill:none;
```
*Sources: `backend/services/wavespeed/generators/speech.py` [backend/services/wavespeed/generators/speech.py:1-175](), `backend/services/wavespeed/generators/video/generation.py` [backend/services/wavespeed/generators/video/generation.py:1-185]()*

---

## 2. Podcast & Video Studio Handlers

API routers orchestrate asynchronous media creation tasks, background workers, and asset persistence.

### Podcast Video and Audio Handlers
*   **Video Generation Tasks**: `backend/api/podcast/handlers/video.py` defines `_execute_podcast_video_task`, which runs inside a `ThreadPoolExecutor` to execute InfiniteTalk scene animations without blocking the FastAPI event loop [backend/api/podcast/handlers/video.py:40-104](). It loads project bibles and analysis contexts from user databases before calling `animate_scene_with_voiceover()` [backend/services/wavespeed/infinitetalk.py] [backend/api/podcast/handlers/video.py:115-164]().
*   **Error Extraction**: `_extract_error_message()` inspects HTTP exceptions and nested JSON strings from WaveSpeed to preserve subscription modal flags and credit warnings for the frontend [backend/api/podcast/handlers/video.py:45-93]().
*   **Audio Management**: `backend/api/podcast/handlers/audio.py` manages voice sample uploads, caching via an in-memory LRU cache (`_voice_sample_cache`), and asset retrieval from tenant workspaces [backend/api/podcast/handlers/audio.py:45-120]().

### Video Studio Avatar Handlers
`backend/api/video_studio/handlers/avatar.py` provides async endpoints for talking avatar video creation (`create_avatar_video`) [backend/api/video_studio/handlers/avatar.py:110-122]().
*   `_process_avatar_generation()` reads temporary uploaded image and audio files, triggers the shared InfiniteTalk service, writes the resulting `.mp4` file to the tenant workspace, and registers the asset via `save_asset_to_library()` [backend/api/video_studio/handlers/avatar.py:16-89]().

```mermaid
graph TD
    Client["Client / UI"] -->|"POST /avatar/create-async"| AvatarRouter["backend/api/video_studio/handlers/avatar.py"]
    AvatarRouter -->|"BackgroundTasks.add_task"| Worker["_process_avatar_generation"]
    Worker -->|"Animate via InfiniteTalk"| WaveSpeed["WaveSpeed Service"]
    Worker -->|"Save Asset"| AssetLibrary["save_asset_to_library()"]
    Worker -->|"Update Status"| TaskManager["task_manager"]

    classDef default stroke:#000,fill:none;
```
*Sources: `backend/api/podcast/handlers/video.py` [backend/api/podcast/handlers/video.py:1-164](), `backend/api/podcast/handlers/audio.py` [backend/api/podcast/handlers/audio.py:1-173](), `backend/api/video_studio/handlers/avatar.py` [backend/api/video_studio/handlers/avatar.py:1-169]()*

---

## 3. Storage Paths and Workspace Isolation

ALwrity enforces strict multi-tenant media isolation. Media assets are scoped to individual user workspaces rather than global directories.

*   **Workspace Root & Sanitization**: `backend/utils/storage_paths.py` provides `sanitize_user_id()` and `get_user_workspace()` to resolve absolute canonical paths under `workspace/workspace_<safe_user_id>/` [backend/utils/storage_paths.py:12-73]().
*   **Media Path Resolution**: `resolve_user_media_path()` builds deep paths (e.g., `workspace/workspace_<id>/media/<module>/<media_type>/`) with path traversal protection [backend/utils/storage_paths.py:75-101]().
*   **Podcast Media Directories**: `backend/api/podcast/constants.py` defines `get_podcast_media_dir()` which resolves directories for audio, image, video, and chart artifacts [backend/api/podcast/constants.py:25-54]().
*   **Media Utility Fallbacks**: `backend/utils/media_utils.py` handles cross-module asset resolution (`resolve_media_path`), checking tenant-scoped assets and supporting backward-compatible reads from legacy global directories [backend/utils/media_utils.py:43-136]().

```mermaid
graph TD
    Request["Media Resolution Request"] -->|user_id, module_name| StorageModule["backend/utils/storage_paths.py"]
    StorageModule -->|"sanitize_user_id()"| SanitizedID["Safe User ID"]
    SanitizedID -->|"get_user_workspace()"| WorkspaceDir["workspace/workspace_<id>/"]
    WorkspaceDir -->|"resolve_user_media_path()"| ConcretePath["Absolute Media Path"]
    ConcretePath -->|"Check existence"| FileExists["File on Disk"]

    classDef default stroke:#000,fill:none;
```
*Sources: `backend/utils/storage_paths.py` [backend/utils/storage_paths.py:1-113](), `backend/utils/media_utils.py` [backend/utils/media_utils.py:1-165](), `backend/api/podcast/constants.py` [backend/api/podcast/constants.py:1-68]()*, `backend/api/podcast/utils.py` [backend/api/podcast/utils.py:1-119]()*

---

## 4. Usage Tracking and Limits

Every video and audio generation operation tracks usage and costs against the user's billing profile.

*   **Usage Tracking Helper**: `_track_video_operation_usage()` in `backend/services/llm_providers/main_video_generation.py` updates the `UsageSummary` table, logs API usage (`APIUsageLog`), and invalidates dashboard caches [backend/services/llm_providers/main_video_generation.py:39-168]().
*   **Frontend Limit Rings**: The frontend component `UsageLimitRings.tsx` visualizes per-period consumption of video calls, audio generation calls, and image operations against plan limits [frontend/src/components/billing/CompactBillingDashboard/components/UsageLimitRings.tsx:21-74]().

```mermaid
graph TD
    VideoOp["Video / Audio Operation"] -->|"Success"| Tracker["_track_video_operation_usage()"]
    Tracker -->|"Update DB"| UsageSummary["UsageSummary Table"]
    Tracker -->|"Log Call"| APIUsageLog["APIUsageLog Table"]
    Tracker -->|"Clear Cache"| Cache["clear_dashboard_cache()"]
    Cache --> UI["UsageLimitRings.tsx UI"]

    classDef default stroke:#000,fill:none;
```
*Sources: `backend/services/llm_providers/main_video_generation.py` [backend/services/llm_providers/main_video_generation.py:1-177](), `frontend/src/components/billing/CompactBillingDashboard/components/UsageLimitRings.tsx` [frontend/src/components/billing/CompactBillingDashboard/components/UsageLimitRings.tsx:1-126]()*

---

# Page: Semantic Intelligence Framework (SIF) & Agents

# Semantic Intelligence Framework (SIF) & Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/services/intelligence/sif_agents.py](backend/services/intelligence/sif_agents.py)
- [backend/services/intelligence/sif_singleton_cleanup.py](backend/services/intelligence/sif_singleton_cleanup.py)
- [backend/services/intelligence/txtai_service.py](backend/services/intelligence/txtai_service.py)
- [backend/services/llm_providers/huggingface_provider.py](backend/services/llm_providers/huggingface_provider.py)
- [backend/services/llm_providers/huggingface_provider_clean.py](backend/services/llm_providers/huggingface_provider_clean.py)
- [backend/services/llm_providers/main_text_generation.py](backend/services/llm_providers/main_text_generation.py)
- [backend/services/llm_providers/routing_policy.py](backend/services/llm_providers/routing_policy.py)
- [backend/services/llm_providers/tenant_provider_config.py](backend/services/llm_providers/tenant_provider_config.py)
- [backend/services/product_marketing/personalization_service.py](backend/services/product_marketing/personalization_service.py)
- [backend/tests/test_sif_singleton_cleanup.py](backend/tests/test_sif_singleton_cleanup.py)
- [backend/utils/logger_utils.py](backend/utils/logger_utils.py)
- [docs/SIF/SEO_DASHBOARD_INSIGHTS.md](docs/SIF/SEO_DASHBOARD_INSIGHTS.md)
- [docs/SIF/SIF_AGENTS_TEAM_ARCHITECTURE.md](docs/SIF/SIF_AGENTS_TEAM_ARCHITECTURE.md)
- [docs/flat_file_context/FLAT_FILE_CONTEXT_ENHANCEMENTS_BACKLOG.md](docs/flat_file_context/FLAT_FILE_CONTEXT_ENHANCEMENTS_BACKLOG.md)
- [docs/flat_file_context/FLAT_FILE_CONTEXT_FRAMEWORK_DESIGN.md](docs/flat_file_context/FLAT_FILE_CONTEXT_FRAMEWORK_DESIGN.md)
- [docs/flat_file_context/FLAT_FILE_CONTEXT_PROGRESS_AND_QUICK_WINS.md](docs/flat_file_context/FLAT_FILE_CONTEXT_PROGRESS_AND_QUICK_WINS.md)
- [docs/flat_file_context/FLAT_FILE_CONTEXT_SECURITY_AND_ISOLATION.md](docs/flat_file_context/FLAT_FILE_CONTEXT_SECURITY_AND_ISOLATION.md)
- [docs/flat_file_context/STEP2_FLAT_FILE_CONTEXT_DESIGN.md](docs/flat_file_context/STEP2_FLAT_FILE_CONTEXT_DESIGN.md)
- [docs/flat_file_context/STEP3_FLAT_FILE_CONTEXT_DESIGN.md](docs/flat_file_context/STEP3_FLAT_FILE_CONTEXT_DESIGN.md)
- [frontend/src/services/contentPlanningOrchestrator.ts](frontend/src/services/contentPlanningOrchestrator.ts)

</details>



The Semantic Intelligence Framework (SIF) is the core semantic layer of ALwrity. It provides vector embeddings, semantic search, clustering, and autonomous multi-agent workflows backed by `txtai`. This page serves as a high-level overview of the semantic indexing layer, the agent committee architecture, daily workflow automation, and background task scheduling.

For deep technical details, implementation specifics, and API references, refer to the respective child pages:
- [Semantic Indexing & txtai Service](#4.1)
- [Agent Framework & Specialized Agents](#4.2)
- [Daily Workflow & Task Memory](#4.3)
- [Scheduler & Background Jobs](#4.4)

---

## 4.1. Semantic Indexing & txtai Service

The semantic indexing layer revolves around `TxtaiIntelligenceService`, a per-tenant singleton service that manages FAISS-backed vector indices and embeddings [backend/services/intelligence/txtai_service.py:29-79](). To prevent memory leaks in multi-tenant environments, the framework includes a stale-instance cleanup mechanism governed by `cleanup_stale_instances()` [backend/services/intelligence/sif_singleton_cleanup.py:62-104]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Documents & Queries"] --> B["Vector Embedding Generation"]
    end
    subgraph "Code Entity Space"
        B --> C["TxtaiIntelligenceService (backend/services/intelligence/txtai_service.py:29)"]
        C --> D["FAISS Index (workspace/workspace_{user_id}/indices/txtai)"]
        C --> E["Singleton Manager (backend/services/intelligence/sif_singleton.py)"]
        E --> F["Cleanup Routine (backend/services/intelligence/sif_singleton_cleanup.py:62)"]
    end
```

For complete details on embedding models, index persistence, harvester logic, and remediation pipelines, see [Semantic Indexing & txtai Service](#4.1).

Sources:
- `backend/services/intelligence/txtai_service.py:29-82`
- `backend/services/intelligence/sif_singleton_cleanup.py:62-104`

---

## 4.2. Agent Framework & Specialized Agents

ALwrity employs a "Committee" model rather than a monolithic LLM. Specialized agents act as domain department heads (Strategy Architect, Content Strategist, SEO Specialist, Social Manager, Competitor Analyst) inheriting from `BaseALwrityAgent` [docs/SIF/SIF_AGENTS_TEAM_ARCHITECTURE.md:16-33](). These agents coordinate via an orchestrator service and share access to the SIF vector memory.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Marketing Strategy Goals"] --> B["Agent Committee Discussion"]
    end
    subgraph "Code Entity Space"
        B --> C["ContentPlanningOrchestrator (frontend/src/services/contentPlanningOrchestrator.ts:25)"]
        C --> D["BaseALwrityAgent (backend/services/intelligence/agents/core_agent_framework.py)"]
        D --> E["Specialized Agents (backend/services/intelligence/sif_agents.py:16)"]
        E --> F["Shared LLM Wrapper (backend/services/intelligence/sif_agents.py:26)"]
    end
```

For detailed specifications on agent task proposals, virtual file system (VFS) context, and the full team catalog, see [Agent Framework & Specialized Agents](#4.2).

Sources:
- `docs/SIF/SIF_AGENTS_TEAM_ARCHITECTURE.md:16-33`
- `backend/services/intelligence/sif_agents.py:16-47`
- `frontend/src/services/contentPlanningOrchestrator.ts:25-82`

---

## 4.3. Daily Workflow & Task Memory

The daily workflow engine synthesizes insights from the agent committee into actionable tasks mapped across six lifecycle pillars. It utilizes provenance tracking and semantic suppression to avoid repetitive or redundant task suggestions. The state is synchronized with the frontend workflow store.

| Workflow Pillar | Component / Service | Description |
| :--- | :--- | :--- |
| **Research** | `Exa / GSC / SIF Harvester` | Gathers competitor data and keyword trends into SIF |
| **Strategy** | `Strategy Architect Agent` | Defines core pillars and content gap opportunities |
| **Creation** | `Blog / LinkedIn / Podcast Studio` | Generates drafts using shared LLM gateways |
| **Optimization** | `SEO Specialist Agent` | Scans for low-hanging fruit and technical flaws |
| **Publishing** | `Publishers & OAuth Targets` | Dispatches content to external platforms |
| **Analytics** | `SEO Dashboard / Team Huddle` | Real-time monitoring and event streaming via SSE |

For full details on provenance logging, semantic suppression, and lifecycle pillars, see [Daily Workflow & Task Memory](#4.3).

Sources:
- `docs/SIF/SEO_DASHBOARD_INSIGHTS.md:31-62`
- `frontend/src/services/contentPlanningOrchestrator.ts:1-25`

---

## 4.4. Scheduler & Background Jobs

Background automation is managed by `TaskScheduler`, which executes recurring asynchronous workflows such as competitor analysis sweeps, SIF index recalculations, OAuth token monitoring, and website audits. The scheduler status and history are exposed via dedicated dashboard endpoints and UI panels.

For technical details on worker executors, background execution policies, and the scheduler dashboard interface, see [Scheduler & Background Jobs](#4.4).

Sources:
- `docs/SIF/SEO_DASHBOARD_INSIGHTS.md:76-83`

---

# Page: Semantic Indexing & txtai Service

# Semantic Indexing & txtai Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/services/intelligence/harvester.py](backend/services/intelligence/harvester.py)
- [backend/services/intelligence/sif_agents.py](backend/services/intelligence/sif_agents.py)
- [backend/services/intelligence/sif_async_helpers.py](backend/services/intelligence/sif_async_helpers.py)
- [backend/services/intelligence/sif_error_decorators.py](backend/services/intelligence/sif_error_decorators.py)
- [backend/services/intelligence/sif_index_remediation.py](backend/services/intelligence/sif_index_remediation.py)
- [backend/services/intelligence/sif_seed_terms.py](backend/services/intelligence/sif_seed_terms.py)
- [backend/services/intelligence/sif_singleton.py](backend/services/intelligence/sif_singleton.py)
- [backend/services/intelligence/sif_singleton_cleanup.py](backend/services/intelligence/sif_singleton_cleanup.py)
- [backend/services/intelligence/txtai_service.py](backend/services/intelligence/txtai_service.py)
- [backend/services/llm_providers/huggingface_provider.py](backend/services/llm_providers/huggingface_provider.py)
- [backend/services/llm_providers/huggingface_provider_clean.py](backend/services/llm_providers/huggingface_provider_clean.py)
- [backend/services/llm_providers/main_text_generation.py](backend/services/llm_providers/main_text_generation.py)
- [backend/services/llm_providers/routing_policy.py](backend/services/llm_providers/routing_policy.py)
- [backend/services/llm_providers/tenant_provider_config.py](backend/services/llm_providers/tenant_provider_config.py)
- [backend/services/product_marketing/personalization_service.py](backend/services/product_marketing/personalization_service.py)
- [backend/tests/test_sif_harvester_no_fake_data.py](backend/tests/test_sif_harvester_no_fake_data.py)
- [backend/tests/test_sif_helpers.py](backend/tests/test_sif_helpers.py)
- [backend/tests/test_sif_singleton_cleanup.py](backend/tests/test_sif_singleton_cleanup.py)
- [backend/utils/logger_utils.py](backend/utils/logger_utils.py)
- [frontend/src/services/contentPlanningOrchestrator.ts](frontend/src/services/contentPlanningOrchestrator.ts)

</details>



### Purpose and Scope
This document specifies the technical architecture and implementation details of ALwrity's Semantic Intelligence Framework (SIF) indexing layer. Centered around `TxtaiIntelligenceService`, this component provides vector embedding, FAISS-backed semantic search, multi-tenant workspace indexing, rate-limited singleton memory management, web crawling via Exa AI, and index remediation pipelines.

Sources: `backend/services/intelligence/txtai_service.py:1-85` [backend/services/intelligence/txtai_service.py:1-85]()

---

### 1. Core Architecture & `TxtaiIntelligenceService`

The `TxtaiIntelligenceService` class is the central orchestrator for vector embeddings and similarity queries within ALwrity [backend/services/intelligence/txtai_service.py:29-82](). It relies on the `txtai` library and `sentence-transformers/all-MiniLM-L6-v2` (`DEFAULT_MODEL_PATH`) to generate vector representations of documents, user content, and scraped pages.

Key operational characteristics:
- **Tenant Isolation**: Each user maintains an isolated workspace index path (`workspace/workspace_{user_id}/indices/txtai`) [backend/services/intelligence/txtai_service.py:71]().
- **Backend Storage**: Leverages FAISS (`_backend = "faiss"`) for high-performance approximate nearest neighbor (ANN) retrieval [backend/services/intelligence/txtai_service.py:76]().
- **Lazy Initialization**: Initialization of embedding models is deferred via `_ensure_initialized_async()` to avoid blocking the FastAPI event loop during startup [backend/services/intelligence/txtai_service.py:83-110]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["User Semantic Query"] --> B["Vector Embedding Generation"]
    B --> C["Nearest Neighbor Document Retrieval"]
  end

  subgraph "Code Entity Space"
    D["TxtaiIntelligenceService"] --> E["TxtaiIntelligenceService._ensure_initialized_async"]
    E --> F["txtai.Embeddings"]
    F --> G["workspace/workspace_{user_id}/indices/txtai"]
  end

  A -.-> D
  B -.-> E
  C -.-> G
```
*Sources: `backend/services/intelligence/txtai_service.py:29-110` [backend/services/intelligence/txtai_service.py:29-110]()*

---

### 2. Singleton Lifecycle, Thread Safety & Stale Cleanup

To prevent heavy FAISS index models from being repeatedly loaded into memory under concurrent requests, `TxtaiIntelligenceService` implements a thread-safe singleton pattern per `user_id` [backend/services/intelligence/txtai_service.py:48-62]().

#### Singleton Construction & Locking
- `__new__` delegates to `get_singleton()` (`backend/services/intelligence/sif_singleton.py`), protecting access via a class-level `threading.Lock` (`_singleton_lock`) [backend/services/intelligence/txtai_service.py:36-59]().
- Per-user async initialization locks (`_init_locks`) ensure coroutines do not concurrently initialize identical user indices [backend/services/intelligence/txtai_service.py:60-62,92-110]().

#### Memory Leak Remediation (`sif_singleton_cleanup.py`)
Unbounded singleton caches can lead to memory bloat in multi-tenant environments. ALwrity addresses this via `cleanup_stale_instances` in `backend/services/intelligence/sif_singleton_cleanup.py` [backend/services/intelligence/sif_singleton_cleanup.py:1-34]().
- **Usage Stamping**: Every public method updates `instance._last_used = time.time()` via `record_use(instance)` [backend/services/intelligence/sif_singleton_cleanup.py:41-46]().
- **Rate-Limited Sweeps**: Every `_CLEANUP_EVERY_N` (100) calls, `_maybe_cleanup_singleton` evaluates active instances against `_INSTANCE_MAX_AGE_SECONDS` (3600.0s) [backend/services/intelligence/txtai_service.py:136-156]().
- **Eviction Execution**: `cleanup_stale_instances` acquires a lock, scans the instance dictionary, pops expired entries, and returns evicted `user_id` strings for structured logging [backend/services/intelligence/sif_singleton_cleanup.py:62-104]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    H["Concurrent User Requests"] --> I["Request Public Method"]
    I --> J["Check Instance Age & Evict Stale Indices"]
  end

  subgraph "Code Entity Space"
    K["TxtaiIntelligenceService.__new__"] --> L["sif_singleton.get_singleton"]
    I --> M["sif_singleton_cleanup.record_use"]
    M --> N["TxtaiIntelligenceService._maybe_cleanup_singleton"]
    N --> O["sif_singleton_cleanup.cleanup_stale_instances"]
  end

  H -.-> K
  J -.-> O
```
*Sources: `backend/services/intelligence/txtai_service.py:36-62,136-156` [backend/services/intelligence/txtai_service.py:36-62,136-156](), `backend/services/intelligence/sif_singleton_cleanup.py:41-104` [backend/services/intelligence/sif_singleton_cleanup.py:41-104](), `backend/tests/test_sif_singleton_cleanup.py:85-170` [backend/tests/test_sif_singleton_cleanup.py:85-169]()*

---

### 3. Semantic Harvester & Exa AI Integration

The `SemanticHarvesterService` (`backend/services/intelligence/harvester.py`) handles deep web content acquisition to populate semantic indices without triggering IP blocks [backend/services/intelligence/harvester.py:1-13]().

#### Harvesting Workflow
1. **URL Normalization**: Strips whitespace and ensures standard HTTP/HTTPS schemes [backend/services/intelligence/harvester.py:38-48]().
2. **Preflight Subscription & Exa Status Checks**: Verifies provider availability (`ExaService`) and evaluates usage limits via `PricingService` [backend/services/intelligence/harvester.py:57-101]().
3. **Exa Search Execution**: Calls `exa.search_and_contents` with domain-scoped queries (`site:{website_url}`) and text extraction flags [backend/services/intelligence/harvester.py:103-108]().
4. **No-Fake-Data Guarantee (Issue #617 #4)**: If the Exa service is disabled, the harvester returns an empty list `[]` and logs a descriptive warning rather than returning fabricated placeholders like `"Sample Page 1"` which previously polluted production vector indices [backend/services/intelligence/harvester.py:57-76]().

Sources: `backend/services/intelligence/harvester.py:1-144` [backend/services/intelligence/harvester.py:1-144](), `backend/tests/test_sif_harvester_no_fake_data.py:50-96` [backend/tests/test_sif_harvester_no_fake_data.py:50-95]()

---

### 4. Index Remediation & Seed Terms Initialization

To maintain high-quality semantic responses, ALwrity incorporates automated index remediation and domain-specific seed term initialization modules.

- **Index Remediation (`sif_index_remediation.py`)**: Detects corrupted, outdated, or schema-mismatched FAISS indices and triggers automated rebuilding or dimension alignment.
- **Seed Terms (`sif_seed_terms.py`)**: Seeds initial digital marketing, SEO, and content-strategy vocabulary into newly provisioned tenant spaces, bootstrapping immediate semantic similarity search capabilities before user documents are ingested.

Sources: `backend/services/intelligence/sif_index_remediation.py:1-50` [backend/services/intelligence/sif_index_remediation.py:1-50](), `backend/services/intelligence/sif_seed_terms.py:1-50` [backend/services/intelligence/sif_seed_terms.py:1-50]()

---

# Page: Agent Framework & Specialized Agents

# Agent Framework & Specialized Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/images.py](backend/api/images.py)
- [backend/api/podcast/handlers/analysis.py](backend/api/podcast/handlers/analysis.py)
- [backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md](backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md)
- [backend/services/blog_writer/seo/blog_content_seo_analyzer.py](backend/services/blog_writer/seo/blog_content_seo_analyzer.py)
- [backend/services/database.py](backend/services/database.py)
- [backend/services/intelligence/agent_context_vfs.py](backend/services/intelligence/agent_context_vfs.py)
- [backend/services/intelligence/agent_flat_context.py](backend/services/intelligence/agent_flat_context.py)
- [backend/services/intelligence/agents/core_agent_framework.py](backend/services/intelligence/agents/core_agent_framework.py)
- [backend/services/intelligence/agents/specialized/base.py](backend/services/intelligence/agents/specialized/base.py)
- [backend/services/intelligence/agents/specialized/content_guardian.py](backend/services/intelligence/agents/specialized/content_guardian.py)
- [backend/services/intelligence/agents/specialized_agents.py](backend/services/intelligence/agents/specialized_agents.py)
- [backend/services/intelligence/agents/team_catalog.py](backend/services/intelligence/agents/team_catalog.py)
- [backend/services/intelligence/sif_integration.py](backend/services/intelligence/sif_integration.py)
- [backend/services/onboarding/api_key_manager.py](backend/services/onboarding/api_key_manager.py)
- [backend/services/persona/enhanced_linguistic_analyzer.py](backend/services/persona/enhanced_linguistic_analyzer.py)
- [backend/services/research/trends/google_trends_service.py](backend/services/research/trends/google_trends_service.py)
- [backend/services/scheduler/core/scheduler.py](backend/services/scheduler/core/scheduler.py)
- [backend/services/scheduler/executors/deep_competitor_analysis_executor.py](backend/services/scheduler/executors/deep_competitor_analysis_executor.py)
- [backend/services/scheduler/executors/sif_indexing_executor.py](backend/services/scheduler/executors/sif_indexing_executor.py)
- [backend/services/sif_onboarding_service.py](backend/services/sif_onboarding_service.py)
- [backend/services/youtube/youtube_oauth_service.py](backend/services/youtube/youtube_oauth_service.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/test_agent_context_vfs.py](backend/tests/test_agent_context_vfs.py)
- [backend/tests/test_enterprise_gsc_services.py](backend/tests/test_enterprise_gsc_services.py)
- [backend/tests/test_seo_dashboard_routes_smoke.py](backend/tests/test_seo_dashboard_routes_smoke.py)
- [backend/tests/test_sif2_issue_fixes.py](backend/tests/test_sif2_issue_fixes.py)
- [backend/tests/test_sif3_quick_wins.py](backend/tests/test_sif3_quick_wins.py)
- [docs/SIF/TODAYS_TASKS_WORKFLOW_IMPLEMENTATION_PLAN.md](docs/SIF/TODAYS_TASKS_WORKFLOW_IMPLEMENTATION_PLAN.md)
- [frontend/src/components/TeamActivity/AgentHelpModal.tsx](frontend/src/components/TeamActivity/AgentHelpModal.tsx)

</details>



### Purpose and Scope
This page documents the internal architecture of ALwrity's autonomous marketing agent system. It covers the core abstract base class `BaseALwrityAgent`, LLM telemetry via `TrackingLLMWrapper`, the multi-agent committee defined in `AGENT_TEAM_CATALOG`, specialized implementations such as `ContentGuardianAgent`, and the per-user Virtual Filesystem (`AgentContextVFS`) backed by flat JSON context files (`AgentFlatContextStore`).

Sources: 
- `backend/services/intelligence/agents/core_agent_framework.py` [backend/services/intelligence/agents/core_agent_framework.py:1-195]()
- `backend/services/intelligence/agents/team_catalog.py` [backend/services/intelligence/agents/team_catalog.py:1-80]()
- `backend/services/intelligence/agent_flat_context.py` [backend/services/intelligence/agent_flat_context.py:60-85]()
- `backend/services/intelligence/agent_context_vfs.py` [backend/services/intelligence/agent_context_vfs.py:154-165]()

---

## 1. Core Agent Foundation: `BaseALwrityAgent` & Orchestrator

The ALwrity agent architecture relies on `BaseALwrityAgent` defined in `backend/services/intelligence/agents/core_agent_framework.py`. It integrates with txtai's native agent framework (`smolagents`) when available, providing tracing, performance metrics collection (`AgentPerformance`), and structured output structures like `AgentAction`, `TaskProposal`, and `MarketSignal`.

```
+---------------------------------------------------------------------------------+
|                       Natural Language / System Concept                         |
+---------------------------------------------------------------------------------+
                                         |
                                         v
+---------------------------------------------------------------------------------+
|                         Code Entity Mapping Space                               |
|                                                                                 |
|  "Base Marketing Agent"    --> [BaseALwrityAgent] in core_agent_framework.py    |
|  "LLM Telemetry Wrapper"   --> [TrackingLLMWrapper] in core_agent_framework.py  |
|  "Task Proposal Structure" --> [TaskProposal] dataclass                         |
|  "Market Signal Detector"  --> [MarketSignal] dataclass                         |
+---------------------------------------------------------------------------------+
```
*Figure 1: Bridging Natural Language Agent Concepts to Core Code Entities*

Sources: 
- `backend/services/intelligence/agents/core_agent_framework.py` [backend/services/intelligence/agents/core_agent_framework.py:54-195]()

### Key Classes & Wrappers
* `BaseALwrityAgent`: Abstract base class providing common initialization, model binding, and execution tracking for specialized marketing agents [backend/services/intelligence/agents/core_agent_framework.py:173-195]().
* `TrackingLLMWrapper`: Intercepts calls to underlying LLM instances (`__call__` and `generate`) to record duration, prompt tokens, and responses via `track_agent_usage_sync` [backend/services/intelligence/agents/core_agent_framework.py:54-106]().

---

## 2. Specialized Agents & Team Catalog

ALwrity structures its autonomous agents as a 6-member committee defined in `backend/services/intelligence/agents/team_catalog.py`. This catalog includes 5 strategy architects and 1 quality watchdog (`content_guardian`) [backend/tests/test_sif3_quick_wins.py:48-82]().

```
+-------------------------------------------------------------------+
|                        AGENT_TEAM_CATALOG                         |
|  (backend/services/intelligence/agents/team_catalog.py)           |
+-------------------------------------------------------------------+
          |
          +---> [StrategyArchitectAgent] ("Content Strategy")
          +---> [LinkGraphAgent] ("Internal Linking & SEO")
          +---> [CitationExpert] ("Authority & Citations")
          +---> [CompetitorResponseAgent] ("Competitor Gap Analysis")
          +---> [SEOOptimizationAgent] ("Technical SEO")
          +---> [ContentGuardianAgent] ("Quality Watchdog")
```
*Figure 2: Multi-Agent Committee Structure and Module Bindings*

Sources:
- `backend/services/intelligence/agents/team_catalog.py` [backend/services/intelligence/agents/team_catalog.py:1-80]()
- `backend/services/intelligence/agents/specialized/content_guardian.py` [backend/services/intelligence/agents/specialized/content_guardian.py:1-50]()
- `backend/tests/test_sif3_quick_wins.py` [backend/tests/test_sif3_quick_wins.py:48-82]()

---

## 3. Agent Context Virtual Filesystem (VFS) & Flat Context Store

To provide low-latency context access to AI agents without querying relational databases on every inference step, ALwrity utilizes a flat-file workspace abstraction.

### Flat Context Store (`AgentFlatContextStore`)
Located in `backend/services/intelligence/agent_flat_context.py`, this class manages per-user workspace directories containing onboarding state documents (`step2_website_analysis.json`, `step3_research_preferences.json`, `step4_persona_data.json`, `step5_integrations.json`, and `context_manifest.json`) [backend/services/intelligence/agent_flat_context.py:60-85](). It includes HMAC-based per-user secret derivation (`derive_user_secret`) and strict path sandboxing (`_safe_resolve_under`) [backend/services/intelligence/agent_flat_context.py:97-122]().

### Virtual Filesystem (`AgentContextVFS`)
Located in `backend/services/intelligence/agent_context_vfs.py`, `AgentContextVFS` maps virtual shell-like paths to the underlying JSON flat files and integrates `SmartGrepEngine` for streaming pattern matching with contextual windows [backend/services/intelligence/agent_context_vfs.py:85-165]().

```
+---------------------------------------------------------------------------------+
|                       Virtual Path / Flat File Concept                          |
+---------------------------------------------------------------------------------+
                                         |
                                         v
+---------------------------------------------------------------------------------+
|                         Code Entity Mapping Space                               |
|                                                                                 |
|  "Virtual Path Resolver"  --> [AgentContextVFS] in agent_context_vfs.py         |
|  "Flat Storage Manager"   --> [AgentFlatContextStore] in agent_flat_context.py  |
|  "Streaming Grep Engine"  --> [SmartGrepEngine] in agent_context_vfs.py         |
|  "Workspace Root Path"    --> [get_workspace_root] in workspace_paths.py        |
+---------------------------------------------------------------------------------+
```
*Figure 3: Mapping Virtual Context Paths to Code Entities*

Sources:
- `backend/services/intelligence/agent_flat_context.py` [backend/services/intelligence/agent_flat_context.py:60-122]()
- `backend/services/intelligence/agent_context_vfs.py` [backend/services/intelligence/agent_context_vfs.py:85-165]()

---

## 4. Integration with Semantic Intelligence Framework (SIF)

The `SIFIntegrationService` (`backend/services/intelligence/sif_integration.py`) coordinates vector search (via `TxtaiIntelligenceService`), semantic caching, and lazy agent instantiation [backend/services/intelligence/sif_integration.py:44-150]().

| Method Name | Target Agent Class | Fallback / Error Handling |
| :--- | :--- | :--- |
| `get_trend_surfer_agent()` | `TrendSurferAgent` | Catches initialization failures, resets pointer to `None`, raises `RuntimeError` [backend/services/intelligence/sif_integration.py:74-104]() |
| `get_strategy_agent()` | `StrategyArchitectAgent` | Lazy-loads strategy architect with exception recovery [backend/services/intelligence/sif_integration.py:106-128]() |
| `get_guardian_agent()` | `ContentGuardianAgent` | Instantiates quality watchdog with SIF service reference [backend/services/intelligence/sif_integration.py:130-150]() |

Sources:
- `backend/services/intelligence/sif_integration.py` [backend/services/intelligence/sif_integration.py:44-150]()

---

# Page: Daily Workflow & Task Memory

# Daily Workflow & Task Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/today_workflow.py](backend/api/today_workflow.py)
- [backend/models/daily_workflow_models.py](backend/models/daily_workflow_models.py)
- [backend/services/intelligence/agents/agent_orchestrator.py](backend/services/intelligence/agents/agent_orchestrator.py)
- [backend/services/task_memory_service.py](backend/services/task_memory_service.py)
- [backend/services/today_workflow_service.py](backend/services/today_workflow_service.py)
- [backend/test/test_task_memory_service.py](backend/test/test_task_memory_service.py)
- [backend/tests/test_sif3_quick_wins_round2.py](backend/tests/test_sif3_quick_wins_round2.py)
- [backend/tests/test_sif6_today_workflow.py](backend/tests/test_sif6_today_workflow.py)
- [backend/tests/test_today_workflow_pillar_coverage.py](backend/tests/test_today_workflow_pillar_coverage.py)
- [docs/sif3-legacy-framework-audit.md](docs/sif3-legacy-framework-audit.md)
- [frontend/src/components/MainDashboard/components/AnalyzePillarChips.tsx](frontend/src/components/MainDashboard/components/AnalyzePillarChips.tsx)
- [frontend/src/components/MainDashboard/components/CompactSidebar.tsx](frontend/src/components/MainDashboard/components/CompactSidebar.tsx)
- [frontend/src/components/MainDashboard/components/EngagePillarChips.tsx](frontend/src/components/MainDashboard/components/EngagePillarChips.tsx)
- [frontend/src/components/MainDashboard/components/EnhancedTodayChip.tsx](frontend/src/components/MainDashboard/components/EnhancedTodayChip.tsx)
- [frontend/src/components/MainDashboard/components/WorkflowHeroSection.tsx](frontend/src/components/MainDashboard/components/WorkflowHeroSection.tsx)
- [frontend/src/components/MainDashboard/components/WorkflowProgressBar.tsx](frontend/src/components/MainDashboard/components/WorkflowProgressBar.tsx)
- [frontend/src/components/billing/BillingOverview.tsx](frontend/src/components/billing/BillingOverview.tsx)
- [frontend/src/components/billing/CompactBillingDashboard.tsx](frontend/src/components/billing/CompactBillingDashboard.tsx)
- [frontend/src/components/billing/CostBreakdown.tsx](frontend/src/components/billing/CostBreakdown.tsx)
- [frontend/src/components/billing/UsageAlerts.tsx](frontend/src/components/billing/UsageAlerts.tsx)
- [frontend/src/components/billing/UsageTrends.tsx](frontend/src/components/billing/UsageTrends.tsx)
- [frontend/src/components/monitoring/SystemHealthIndicator.tsx](frontend/src/components/monitoring/SystemHealthIndicator.tsx)
- [frontend/src/services/TaskWorkflowOrchestrator.ts](frontend/src/services/TaskWorkflowOrchestrator.ts)
- [frontend/src/stores/workflowStore.ts](frontend/src/stores/workflowStore.ts)
- [frontend/src/types/workflow.ts](frontend/src/types/workflow.ts)

</details>



## Purpose and Scope
This wiki page details the architecture and implementation of ALwrity's daily workflow generation engine and its self-learning task memory subsystem. It covers the six lifecycle pillars, automated calendar-to-pillar resolution, provenance tracking, agent committee generation with fallback handling, debounced semantic vector indexing via `TxtaiIntelligenceService`, semantic suppression, and the frontend Zustand state store (`workflowStore.ts`).

---

## 1. Today-Workflow Generation & Six Lifecycle Pillars

ALwrity structures marketing operations around six core lifecycle pillars: `plan`, `generate`, `publish`, `analyze`, `engage`, and `remarket`. These pillars can be customized via the `ALWRITY_PILLAR_IDS` environment variable [backend/services/today_workflow_service.py:23-40] (`backend/services/today_workflow_service.py:19`).

When a daily workflow is requested via the API router [backend/api/today_workflow.py:163-180] (`backend/api/today_workflow.py:20`), the backend checks for an existing plan or generates a new one [backend/services/today_workflow_service.py:1-187]. Calendar events fetched during grounding are mapped dynamically to their corresponding lifecycle pillars and writers using `_resolve_calendar_pillar()` and `_resolve_calendar_action_url()` [backend/services/today_workflow_service.py:115-172].

### Diagram: Today Workflow Generation Pipeline

```mermaid
graph TD
  Client["Frontend apiClient.get('/api/today-workflow')"] --> Route["backend/api/today_workflow.py:get_today_workflow()"]
  Route --> Service["backend/services/today_workflow_service.py:get_or_create_daily_workflow_plan()"]
  Service --> Grounding["backend/services/today_workflow_service.py:build_grounding_context()"]
  Service --> Committee["backend/services/today_workflow_service.py:generate_agent_enhanced_plan()"]
  Committee --> Check{"Orchestrator Available?"}
  Check -->|Yes| Orchestrator["backend/services/intelligence/agents/agent_orchestrator.py:ALwrityAgentOrchestrator"]
  Check -->|No| Backfill["backend/services/today_workflow_service.py:_build_single_task_for_missing_pillar()"]
  Orchestrator --> DBWrite["models/daily_workflow_models.py:DailyWorkflowPlan & DailyWorkflowTask"]
  Backfill --> DBWrite
  DBWrite --> Payload["backend/api/today_workflow.py:_build_workflow_payload()"]
```
*Sources: [backend/api/today_workflow.py:1-180](), [backend/services/today_workflow_service.py:1-187]()*, [backend/services/intelligence/agents/agent_orchestrator.py:1-82]()

---

## 2. Provenance Tracking & Quality Validation

Every generated workflow plan maintains a provenance trail to document how its tasks were formulated [backend/services/today_workflow_service.py:1-187] (`backend/api/today_workflow.py:135-152`). The provenance metadata captures:
* **Generation Mode**: Distinguishes between `agent_committee`, `llm_pillar_backfill`, `llm_generation`, and `controlled_fallback` [frontend/src/components/MainDashboard/components/WorkflowProgressBar.tsx:85-93].
* **Committee Agent Count**: Tracks the exact number of agents polled from the event log rather than surviving task counts [backend/tests/test_sif6_today_workflow.py:159-167].
* **Fallback Used**: A boolean flag (`fallback_used`) set when the agent orchestrator is unavailable or encounters an unhandled runtime error, preventing silent empty plans [backend/tests/test_sif6_today_workflow.py:25-60].
* **Contextuality Validation**: Evaluates the plan against `ALWRITY_PLAN_CONTEXT_THRESHOLD` (default `0.65`) [backend/services/today_workflow_service.py:43-64].

*Sources: [backend/services/today_workflow_service.py:1-187](), [backend/api/today_workflow.py:135-152](), [backend/tests/test_sif6_today_workflow.py:25-167]()*

---

## 3. Task Memory & Semantic Suppression (`TaskMemoryService`)

The `TaskMemoryService` class manages long-term task retention, deduplication, and semantic intelligence [backend/services/task_memory_service.py:33-152]. It prevents redundant task suggestions and suppresses previously dismissed recommendations.

### Key Mechanisms
1. **Exact Deduplication**: Computes an SHA-256 hash using `_compute_hash()` based on normalized lowercase titles and descriptions (`backend/services/task_memory_service.py:64-67`).
2. **Semantic Suppression**: Leverages `TxtaiIntelligenceService` to index tasks and evaluate semantic similarity against previously dismissed or skipped tasks (`SUPPRESSED_STATUSES = {"dismissed", "rejected", "skipped"}`) when the similarity score exceeds `SEMANTIC_SUPPRESSION_SCORE_THRESHOLD = 0.85` [backend/services/task_memory_service.py:20-21] (`backend/services/task_memory_service.py:42-46`).
3. **Debounced Vector Indexing**: To prevent synchronous O(N) disk I/O bottlenecks during burst task completions, `TaskMemoryService` coalesces upserts and debounces vector saves via `_schedule_debounced_flush()` and `_flush()` (default debounce: `5.0` seconds or `10` batch size) [backend/services/task_memory_service.py:23-31] (`backend/services/task_memory_service.py:105-141`).
4. **Canonical Routing**: All task outcome records route through the canonical `TxtaiIntelligenceService.index_content()` method [backend/tests/test_sif6_today_workflow.py:64-113] (`backend/services/task_memory_service.py:153-167`).

### Diagram: Task Memory & Semantic Suppression Flow

```mermaid
graph TD
  CompleteTask["frontend/src/stores/workflowStore.ts:completeTask()"] --> APIUpdate["backend/api/today_workflow.py:update_task_status()"]
  APIUpdate --> MemorySvc["backend/services/task_memory_service.py:TaskMemoryService.record_task_outcome()"]
  MemorySvc --> Hash["Compute task_hash SHA256"]
  MemorySvc --> DBHistory["Persist to TaskHistory Table"]
  MemorySvc --> TxtaiService["backend/services/intelligence/txtai_service.py:TxtaiIntelligenceService.index_content()"]
  TxtaiService --> Debounce["backend/services/task_memory_service.py:_schedule_debounced_flush()"]
  Debounce --> Disk["Flush FAISS Vector Index to Disk"]
```
*Sources: [backend/services/task_memory_service.py:33-152](), [backend/api/today_workflow.py:1-180](), [backend/services/intelligence/txtai_service.py:1-82]()*

---

## 4. Frontend Workflow State Management (`workflowStore.ts`)

The frontend manages daily workflow state using a Zustand store (`useWorkflowStore`) configured with persistence middleware [frontend/src/stores/workflowStore.ts:1-152].

### Core Capabilities
* **Server Workflow Normalization**: `normalizeServerWorkflow()` cleans and validates task dependencies (parsing JSON strings or arrays) to ensure safe UI rendering [frontend/src/stores/workflowStore.ts:19-49].
* **Progress & Navigation Calculation**: `computeProgressAndNavigation()` derives completion percentages, active task indices, remaining time estimations, and navigation pointers (`currentTask`, `nextTask`, `previousTask`) from the task array [frontend/src/stores/workflowStore.ts:63-103].
* **API Integration**: Connects to the `/api/today-workflow` endpoint to load workflows, trigger plan generation, and update task statuses [frontend/src/stores/workflowStore.ts:123-149] (`frontend/src/stores/workflowStore.ts:170`).
* **UI Integration**: Components like `WorkflowProgressBar` [frontend/src/components/MainDashboard/components/WorkflowProgressBar.tsx:30-94] and pillar-specific chips (`EngagePillarChips` [frontend/src/components/MainDashboard/components/EngagePillarChips.tsx:22-75], `AnalyzePillarChips` [frontend/src/components/MainDashboard/components/AnalyzePillarChips.tsx:21-74]) bind directly to the store to display real-time execution progress and provenance badges.

*Sources: [frontend/src/stores/workflowStore.ts:1-152](), [frontend/src/components/MainDashboard/components/WorkflowProgressBar.tsx:30-94](), [frontend/src/components/MainDashboard/components/EngagePillarChips.tsx:22-75](), [frontend/src/components/MainDashboard/components/AnalyzePillarChips.tsx:21-74]()*

---

# Page: Scheduler & Background Jobs

# Scheduler & Background Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/research_config.py](backend/api/research_config.py)
- [backend/api/scheduler_dashboard.py](backend/api/scheduler_dashboard.py)
- [backend/models/onboarding.py](backend/models/onboarding.py)
- [backend/services/ai_service_manager.py](backend/services/ai_service_manager.py)
- [backend/services/database.py](backend/services/database.py)
- [backend/services/intelligence/agents/core_agent_framework.py](backend/services/intelligence/agents/core_agent_framework.py)
- [backend/services/intelligence/agents/specialized/base.py](backend/services/intelligence/agents/specialized/base.py)
- [backend/services/intelligence/agents/specialized/content_guardian.py](backend/services/intelligence/agents/specialized/content_guardian.py)
- [backend/services/intelligence/sif_integration.py](backend/services/intelligence/sif_integration.py)
- [backend/services/llm_providers/wavespeed_provider.py](backend/services/llm_providers/wavespeed_provider.py)
- [backend/services/persona/facebook/facebook_persona_scheduler.py](backend/services/persona/facebook/facebook_persona_scheduler.py)
- [backend/services/persona/facebook/facebook_persona_service.py](backend/services/persona/facebook/facebook_persona_service.py)
- [backend/services/research/research_persona_prompt_builder.py](backend/services/research/research_persona_prompt_builder.py)
- [backend/services/scheduler/core/failure_detection_service.py](backend/services/scheduler/core/failure_detection_service.py)
- [backend/services/scheduler/core/oauth_task_restoration.py](backend/services/scheduler/core/oauth_task_restoration.py)
- [backend/services/scheduler/core/scheduler.py](backend/services/scheduler/core/scheduler.py)
- [backend/services/scheduler/core/website_analysis_task_restoration.py](backend/services/scheduler/core/website_analysis_task_restoration.py)
- [backend/services/scheduler/executors/deep_competitor_analysis_executor.py](backend/services/scheduler/executors/deep_competitor_analysis_executor.py)
- [backend/services/seo/advertools_service.py](backend/services/seo/advertools_service.py)
- [backend/services/youtube/youtube_oauth_service.py](backend/services/youtube/youtube_oauth_service.py)
- [backend/tests/test_onboarding_step3_fixes.py](backend/tests/test_onboarding_step3_fixes.py)
- [frontend/src/api/schedulerDashboard.ts](frontend/src/api/schedulerDashboard.ts)
- [frontend/src/components/SchedulerDashboard/TaskMonitoringTabs.tsx](frontend/src/components/SchedulerDashboard/TaskMonitoringTabs.tsx)
- [frontend/src/hooks/useSchedulerTaskAlerts.ts](frontend/src/hooks/useSchedulerTaskAlerts.ts)
- [frontend/src/pages/SchedulerDashboard.tsx](frontend/src/pages/SchedulerDashboard.tsx)

</details>



## Purpose and Scope

The ALwrity Scheduler & Background Jobs subsystem orchestrates asynchronous, recurring, and event-driven background tasks such as deep competitor analysis, Semantic Intelligence Framework (SIF) indexing, OAuth token monitoring, and automated website audits. Built upon `APScheduler` [backend/services/scheduler/core/scheduler.py:11-14]() and a pluggable executor framework, the scheduler operates within multi-tenant SQLite workspaces [backend/services/database.py:61-62](), enforcing strict user isolation [backend/services/scheduler/core/scheduler.py:52-60]() and fault-tolerant task execution [backend/services/scheduler/core/scheduler.py:102-103](). 

This page covers the core `TaskScheduler` implementation, specialized task executors, task restoration lifecycles, backend API routes, and the terminal-themed React dashboard UI.

---

## 1. Core Task Scheduler Architecture

The core scheduler engine is defined in `backend/services/scheduler/core/scheduler.py` as the `TaskScheduler` class [backend/services/scheduler/core/scheduler.py:42-43](). It wraps `AsyncIOScheduler` configured with UTC timezone [backend/services/scheduler/core/scheduler.py:84-85](), job coalescing, and a one-hour misfire grace period [backend/services/scheduler/core/scheduler.py:86-90]().

Key architectural features include:
- **Pluggable Registry**: `TaskRegistry` manages mapping between task types, their corresponding `TaskExecutor` implementations, and database task loaders [backend/services/scheduler/core/scheduler.py:96-97, 159-173]().
- **User Isolation**: All task queries, execution logs, and statistics are scoped by `user_id` to guarantee tenant segregation [backend/services/scheduler/core/scheduler.py:55-60]().
- **Execution Leases**: A lease registry (`self._task_leases`) with configurable TTL prevents duplicate task dispatch across concurrent check cycles [backend/services/scheduler/core/scheduler.py:137-139]().
- **Leader & Desktop Mode**: Designed for local-first desktop usage where the instance acts as the dedicated leader (`self._is_leader = True`) without requiring external advisory locks [backend/services/scheduler/core/scheduler.py:126-132]().

```mermaid
graph TD
    subgraph "Scheduler Core Space"
        TS["TaskScheduler\n(backend/services/scheduler/core/scheduler.py)"] --> AIS["AsyncIOScheduler\n(apscheduler.schedulers.asyncio)"]
        TS --> TR["TaskRegistry\n(backend/services/scheduler/core/task_registry.py)"]
        TS --> EH["SchedulerExceptionHandler\n(backend/services/scheduler/core/exception_handler.py)"]
    end

    subgraph "Execution & State Space"
        TR --> EX["TaskExecutor\n(backend/services/scheduler/core/executor_interface.py)"]
        EX --> TEH["execute_task_async\n(backend/services/scheduler/core/task_execution_handler.py)"]
        TS --> DB["Multi-Tenant SQLite Session\n(services.database.get_session_for_user)"]
    end

    AIS -->|"Triggers Check Cycle"| TS
    TS -->|"Loads Due Tasks"| TR
    TEH -->|"Persists Results"| DB

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class TS,AIS,TR,EH,EX,TEH,DB default;
```
*Figure 4.4.1: Natural Language to Code Entity Mapping for `TaskScheduler` and execution subsystems.*

Sources:
- `backend/services/scheduler/core/scheduler.py:42-173`

---

## 2. Specialized Task Executors

ALwrity provides dedicated task executors that inherit from the base `TaskExecutor` interface [backend/services/scheduler/core/executor_interface.py](). Each executor handles a distinct background domain.

### Deep Competitor Analysis Executor
Implemented in `backend/services/scheduler/executors/deep_competitor_analysis_executor.py` [backend/services/scheduler/executors/deep_competitor_analysis_executor.py:24](), the `DeepCompetitorAnalysisExecutor` manages automated competitor crawling, strategic insight generation, and persistence into user workspaces.

```mermaid
sequenceDiagram
    participant TS as TaskScheduler<br/>(scheduler.py)
    participant DCAE as DeepCompetitorAnalysisExecutor<br/>(deep_competitor_analysis_executor.py)
    participant DCAS as DeepCompetitorAnalysisService<br/>(deep_competitor_analysis_service.py)
    participant DB as SQLite DB<br/>(database.py)

    TS->>DCAE: execute_task(task, db)
    DCAE->>DB: Log task status = "running"
    DCAE->>DCAS: run(user_id, website_analysis, competitors)
    Note over DCAE,DCAS: Enforces 10-minute timeout & max competitor caps
    DCAS-->>DCAE: Returns strategic report / analysis data
    DCAE->>DB: Update task last_success & persist report history
    DCAE-->>TS: Return TaskExecutionResult(success=True)
```
*Figure 4.4.2: Execution flow and class interactions for deep competitor analysis.*

Key execution parameters managed by `DeepCompetitorAnalysisExecutor`:
- **Hard Timeout**: `DEEP_COMPETITOR_TIMEOUT_SECONDS = 600` [backend/services/scheduler/executors/deep_competitor_analysis_executor.py:20]().
- **Competitor Caps**: `DEEP_COMPETITOR_MAX_COMPETITORS = 3` to control LLM pressure [backend/services/scheduler/executors/deep_competitor_analysis_executor.py:21]().
- **Fallback Handling**: Automatically pauses tasks if no competitors are configured in research preferences or onboarding data [backend/services/scheduler/executors/deep_competitor_analysis_executor.py:54-80]().

Sources:
- `backend/services/scheduler/executors/deep_competitor_analysis_executor.py:1-143`

---

## 3. Task Restoration & Lifecycle Management

To ensure scheduled jobs persist across backend restarts, the scheduler relies on domain-specific restoration modules invoked during startup.

| Restoration Module | Source Path | Target Tasks / Domain |
| :--- | :--- | :--- |
| **Persona Jobs** | `backend/services/scheduler/core/job_restoration.py` [backend/services/scheduler/core/scheduler.py:31]() | User persona refresh schedules |
| **OAuth Monitoring** | `backend/services/scheduler/core/oauth_task_restoration.py` [backend/services/scheduler/core/scheduler.py:32]() | Token validity and refresh alerts |
| **Website Analysis** | `backend/services/scheduler/core/website_analysis_task_restoration.py` [backend/services/scheduler/core/scheduler.py:33]() | Periodic site audits and crawl tasks |
| **Platform Insights** | `backend/services/scheduler/core/platform_insights_task_restoration.py` [backend/services/scheduler/core/scheduler.py:34]() | Analytics aggregation jobs |
| **Advertools Tasks** | `backend/services/scheduler/core/advertools_task_restoration.py` [backend/services/scheduler/core/scheduler.py:35]() | Sitemap and SEO auditing tasks |

Database schema safety is automatically maintained during startup via backfill utilities such as `_ensure_scheduler_task_columns` in `backend/services/database.py`, ensuring tables like `advertools_tasks`, `sif_indexing_tasks`, and `deep_competitor_analysis_tasks` contain required tracking columns (`started_at`, `last_heartbeat`) [backend/services/database.py:136-146]().

Sources:
- `backend/services/database.py:136-157`
- `backend/services/scheduler/core/scheduler.py:31-36`

---

## 4. Scheduler Dashboard & API

The scheduler provides an administrative dashboard UI built with React and Material-UI (`frontend/src/pages/SchedulerDashboard.tsx`) [frontend/src/pages/SchedulerDashboard.tsx:1-40]() that communicates with backend endpoints (`backend/api/scheduler_dashboard.py`).

### Frontend Architecture
- **Terminal Theme**: Styled with a high-contrast dark terminal palette (`#0a0a0a` background, `#00ff00` text) utilizing custom styled components (`TerminalContainer`, `TerminalHeader`, `MetricBubble`) [frontend/src/pages/SchedulerDashboard.tsx:43-170]().
- **Live Polling & Alerts**: Uses `useSchedulerTaskAlerts` to poll task failure states and intervention requirements every 60 seconds [frontend/src/pages/SchedulerDashboard.tsx:202-206]().
- **Modular Components**: Integrates `SchedulerJobsTree`, `ExecutionLogsTable`, `FailuresInsights`, `SchedulerCharts`, and `TaskMonitoringTabs` into a single observability interface [frontend/src/pages/SchedulerDashboard.tsx:31-36]().

Sources:
- `frontend/src/pages/SchedulerDashboard.tsx:1-207`

---

# Page: Onboarding & Persona System

# Onboarding & Persona System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/OnboardingWizard/IntegrationsStep.tsx](frontend/src/components/OnboardingWizard/IntegrationsStep.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep.tsx](frontend/src/components/OnboardingWizard/WebsiteStep.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx](frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep/components/index.ts](frontend/src/components/OnboardingWizard/WebsiteStep/components/index.ts)
- [frontend/src/components/OnboardingWizard/Wizard.tsx](frontend/src/components/OnboardingWizard/Wizard.tsx)
- [frontend/src/components/OnboardingWizard/common/LinkedInPlatformCard.tsx](frontend/src/components/OnboardingWizard/common/LinkedInPlatformCard.tsx)
- [frontend/src/components/OnboardingWizard/common/PlatformSection.tsx](frontend/src/components/OnboardingWizard/common/PlatformSection.tsx)
- [frontend/src/components/OnboardingWizard/common/usePlatformConnections.ts](frontend/src/components/OnboardingWizard/common/usePlatformConnections.ts)
- [frontend/src/components/WixCallbackPage/WixCallbackPage.tsx](frontend/src/components/WixCallbackPage/WixCallbackPage.tsx)

</details>



The Onboarding & Persona System serves as the foundational entry portal and psychological grounding engine for ALwrity. Its primary objective is to capture user intent, inspect target web properties, configure third-party publishing and analytics integrations, and synthesize a robust "Brand Persona Brain." This synthesized persona ensures that every subsequent content studio—whether generating long-form blog posts, podcast scripts, or social media updates—maintains strict alignment with the user's authentic brand voice, tone, and strategic goals.

---

## 5.1 Onboarding Wizard (Frontend Steps)

The frontend onboarding experience is orchestrated by `Wizard.tsx` [frontend/src/components/OnboardingWizard/Wizard.tsx:43-52](), which manages multi-step state progression, step validation [frontend/src/components/OnboardingWizard/Wizard.tsx:87-114](), and persistent local caching [frontend/src/components/OnboardingWizard/Wizard.tsx:129-136](). The wizard guides users through five discrete phases: website analysis (`WebsiteStep.tsx`), competitor research (`CompetitorAnalysisStep.tsx`), personalization (`PersonalizationStep.tsx`), integrations (`IntegrationsStep.tsx`), and final setup completion.

Within the website and integrations steps, specialized components handle URL validation, content crawling feedback, and OAuth token exchanges for platforms like WordPress, Wix, Google Search Console, Bing Webmaster Tools, and LinkedIn [frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx:61-66](), [frontend/src/components/OnboardingWizard/common/LinkedInPlatformCard.tsx:67-77]().

For detailed component hierarchies, UI state machines, and step specifications, see [Onboarding Wizard (Frontend Steps)](#5.1)().

```mermaid
graph TD
    UserOnboarding["User Onboarding Flow"] --> WizardRoot["Wizard Component"]
    WizardRoot --> WebsiteAnalysis["Website Step"]
    WizardRoot --> CompetitorResearch["Research Step"]
    WizardRoot --> PersonalizationEngine["Personalization Step"]
    WizardRoot --> PlatformIntegrations["Integrations Step"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    
    style WizardRoot fill:#f4f4f4,stroke:#333,stroke-width:2px;
    style WebsiteAnalysis fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style CompetitorResearch fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style PersonalizationEngine fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style PlatformIntegrations fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

**Code Entity Mapping:**
- `Wizard.tsx`: `frontend/src/components/OnboardingWizard/Wizard.tsx:43-52`
- `WebsiteStep.tsx`: `frontend/src/components/OnboardingWizard/WebsiteStep.tsx:74-111`
- `IntegrationsStep.tsx`: `frontend/src/components/OnboardingWizard/IntegrationsStep.tsx:24-30`
- `WebsiteIntegrationsSection.tsx`: `frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx:61-66`

Sources: `frontend/src/components/OnboardingWizard/Wizard.tsx:43-172`, `frontend/src/components/OnboardingWizard/WebsiteStep.tsx:74-133`, `frontend/src/components/OnboardingWizard/IntegrationsStep.tsx:19-30`, `frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx:61-125`

---

## 5.2 Onboarding Backend Services

The backend infrastructure supporting the onboarding workflow is responsible for handling step management routes, progress persistence, asynchronous website scraping, and API key provisioning. Operating in conjunction with Clerk authentication middleware, the backend ensures that user workspaces map securely to isolated configurations and stored analysis data.

These services coordinate website intake automation—fetching sitemaps, extracting SEO metadata, and feeding raw text content into the semantic processing pipeline. They also oversee secure credential management for external publishing targets and analytics providers.

For deep technical details on FastAPI router endpoints, background worker coordination, and database persistence models, see [Onboarding Backend Services](#5.2)().

```mermaid
graph TD
    ClientRequest["FastAPI Client Request"] --> OnboardingRouter["Onboarding API Router"]
    OnboardingRouter --> StepManager["Step Management Service"]
    OnboardingRouter --> CrawlerAutomation["Website Intake & Scraper"]
    OnboardingRouter --> KeyManager["API Key Management"]
    StepManager --> DBPersistence["User Workspace Persistence"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    
    style OnboardingRouter fill:#f4f4f4,stroke:#333,stroke-width:2px;
    style StepManager fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style CrawlerAutomation fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style KeyManager fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

**Code Entity Mapping:**
- FastAPI Routes: `backend/app/api/onboarding_utils.py`
- Website Automation: `backend/app/services/website_intake.py`
- Credential Storage: `backend/app/services/api_key_manager.py`

Sources: `frontend/src/components/OnboardingWizard/Wizard.tsx:71-84`, `frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx:75-125`

---

## 5.3 Persona & Brand Voice

The Persona & Brand Voice system acts as the central cognitive brain for ALwrity. Powered by specialized services such as `persona_analysis_service`, this module evaluates linguistic patterns, vocabulary complexity, emotional resonance, and industry context extracted during the website crawl. 

The resulting profile goes beyond a static description; it generates platform-specific persona adaptations (e.g., professional tone for LinkedIn, conversational tone for blogs) and integrates directly into the chat context and prompt generation pipelines. This guarantees that all AI-generated assets adhere consistently to the established brand guidelines.

For comprehensive documentation on linguistic analyzers, platform persona overrides, and persona chat context integration, see [Persona & Brand Voice](#5.3)().

```mermaid
graph TD
    RawCrawlData["Crawled Website Data"] --> PersonaService["persona_analysis_service"]
    PersonaService --> LinguisticAnalyzer["Linguistic & Tone Analyzer"]
    LinguisticAnalyzer --> BrandBrain["Brand Persona Brain"]
    BrandBrain --> PlatformAdaptation["Platform Persona Adaptation"]
    BrandBrain --> LLMPromptInjection["Content Generation Grounding"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    
    style PersonaService fill:#f4f4f4,stroke:#333,stroke-width:2px;
    style LinguisticAnalyzer fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style BrandBrain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    style PlatformAdaptation fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

**Code Entity Mapping:**
- Persona Analysis Service: `backend/app/services/persona_analysis_service.py`
- Linguistic Analysis Engine: `backend/app/services/linguistic_analyzer.py`
- Context Injection: `backend/app/agents/persona_chat_context.py`

Sources: `frontend/src/components/OnboardingWizard/Wizard.tsx:97-105`, `frontend/src/components/OnboardingWizard/WebsiteStep.tsx:98-102`

---

# Page: Onboarding Wizard (Frontend Steps)

# Onboarding Wizard (Frontend Steps)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/api/brandAssets.ts](frontend/src/api/brandAssets.ts)
- [frontend/src/components/ContentPlanningDashboard/components/CalendarGenerationModal/CalendarGenerationModal.tsx](frontend/src/components/ContentPlanningDashboard/components/CalendarGenerationModal/CalendarGenerationModal.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/CalendarWizardSteps/CalendarConfigurationStep.tsx](frontend/src/components/ContentPlanningDashboard/components/CalendarWizardSteps/CalendarConfigurationStep.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/CalendarWizardSteps/hooks/useCalendarWizardState.ts](frontend/src/components/ContentPlanningDashboard/components/CalendarWizardSteps/hooks/useCalendarWizardState.ts)
- [frontend/src/components/ContentPlanningDashboard/tabs/ContentStrategyTab.tsx](frontend/src/components/ContentPlanningDashboard/tabs/ContentStrategyTab.tsx)
- [frontend/src/components/ContentPlanningDashboard/tabs/CreateTab.tsx](frontend/src/components/ContentPlanningDashboard/tabs/CreateTab.tsx)
- [frontend/src/components/ImageStudio/AssetLibraryComponents/AssetFilters.tsx](frontend/src/components/ImageStudio/AssetLibraryComponents/AssetFilters.tsx)
- [frontend/src/components/ImageStudio/CreateStudioCostAlerts.tsx](frontend/src/components/ImageStudio/CreateStudioCostAlerts.tsx)
- [frontend/src/components/LinkedInWriter/components/FactCheckResults.tsx](frontend/src/components/LinkedInWriter/components/FactCheckResults.tsx)
- [frontend/src/components/OnboardingWizard/ApiKeyStep.tsx](frontend/src/components/OnboardingWizard/ApiKeyStep.tsx)
- [frontend/src/components/OnboardingWizard/BusinessDescriptionStep.tsx](frontend/src/components/OnboardingWizard/BusinessDescriptionStep.tsx)
- [frontend/src/components/OnboardingWizard/IntegrationsStep.tsx](frontend/src/components/OnboardingWizard/IntegrationsStep.tsx)
- [frontend/src/components/OnboardingWizard/PersonaStep/PersonaLoadingState.tsx](frontend/src/components/OnboardingWizard/PersonaStep/PersonaLoadingState.tsx)
- [frontend/src/components/OnboardingWizard/PersonalizationStep/components/TestPersonaModal.tsx](frontend/src/components/OnboardingWizard/PersonalizationStep/components/TestPersonaModal.tsx)
- [frontend/src/components/OnboardingWizard/PersonalizationStep/components/VoiceAvatarPlaceholder.tsx](frontend/src/components/OnboardingWizard/PersonalizationStep/components/VoiceAvatarPlaceholder.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep.tsx](frontend/src/components/OnboardingWizard/WebsiteStep.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx](frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep/components/index.ts](frontend/src/components/OnboardingWizard/WebsiteStep/components/index.ts)
- [frontend/src/components/OnboardingWizard/Wizard.tsx](frontend/src/components/OnboardingWizard/Wizard.tsx)
- [frontend/src/components/OnboardingWizard/common/GSCPlatformCard.tsx](frontend/src/components/OnboardingWizard/common/GSCPlatformCard.tsx)
- [frontend/src/components/OnboardingWizard/common/LinkedInPlatformCard.tsx](frontend/src/components/OnboardingWizard/common/LinkedInPlatformCard.tsx)
- [frontend/src/components/OnboardingWizard/common/PlatformCard.tsx](frontend/src/components/OnboardingWizard/common/PlatformCard.tsx)
- [frontend/src/components/OnboardingWizard/common/PlatformSection.tsx](frontend/src/components/OnboardingWizard/common/PlatformSection.tsx)
- [frontend/src/components/OnboardingWizard/common/WixPlatformCard.tsx](frontend/src/components/OnboardingWizard/common/WixPlatformCard.tsx)
- [frontend/src/components/OnboardingWizard/common/WordPressOAuthPlatformCard.tsx](frontend/src/components/OnboardingWizard/common/WordPressOAuthPlatformCard.tsx)
- [frontend/src/components/OnboardingWizard/common/usePlatformConnections.ts](frontend/src/components/OnboardingWizard/common/usePlatformConnections.ts)
- [frontend/src/components/TextEditor/ContentPreviewHeaderComponents/PersonaChip.tsx](frontend/src/components/TextEditor/ContentPreviewHeaderComponents/PersonaChip.tsx)
- [frontend/src/components/WixCallbackPage/WixCallbackPage.tsx](frontend/src/components/WixCallbackPage/WixCallbackPage.tsx)
- [frontend/src/components/shared/VoiceSelector.tsx](frontend/src/components/shared/VoiceSelector.tsx)

</details>



### Purpose and Scope
This document covers the technical architecture and implementation details of the ALwrity Onboarding Wizard frontend. The wizard (`Wizard.tsx`) orchestrates a multi-step intake flow designed to capture organizational identity, crawl web assets, analyze competitor landscapes, synthesize brand voice/personas, and connect external publishing/analytics platforms.

---

## 1. Wizard Core Orchestration (`Wizard.tsx`)

The `Wizard` component acts as the parent state container for the entire onboarding workflow. It manages step navigation (`activeStep`), step validation (`isStepDataValid`), local storage persistence, and periodic background task polling via `apiClient`.

```mermaid
title "Wizard State Machine & Navigation Flow"
graph TD
    subcode ["Code Entity Space"]
    W["Wizard.tsx:43-172"]
    V["isStepDataValid():87-114"]
    S0["WebsiteStep.tsx:74"]
    S1["CompetitorAnalysisStep.tsx"]
    S2["PersonalizationStep.tsx"]
    S3["IntegrationsStep.tsx:24"]
    API["apiClient.get('/api/onboarding/tasks/status')"]
    end

    subnl ["Natural Language Space"]
    Start["User Starts Onboarding"] --> W
    W -->|Active Step Index| V
    V -->|Step 0: Website| S0
    V -->|Step 1: Research| S1
    V -->|Step 2: Personalization| S2
    V -->|Step 3-4: Integrations & Finish| S3
    W -->|Background Poll| API
```

### Key Functions & State Management
* **`activeStep` & Navigation**: Tracks the current zero-indexed step. Persists step metadata through `localStorage` to survive page refreshes `[frontend/src/components/OnboardingWizard/Wizard.tsx:129-136]()`.
* **Validation Registry (`isStepDataValid`)**: Evaluates whether the user has provided sufficient data for the current step before enabling forward navigation `[frontend/src/components/OnboardingWizard/Wizard.tsx:87-114]()`.
* **Background Task Polling**: Queries `/api/onboarding/tasks/status` every 60 seconds once past the initial step to track asynchronous background jobs (e.g., SIF indexing) `[frontend/src/components/OnboardingWizard/Wizard.tsx:69-84]()`.

Sources: `frontend/src/components/OnboardingWizard/Wizard.tsx`

---

## 2. Website Analysis & Business Intake Steps

The first phase of onboarding captures the user's domain and business details, triggering automated content architecture mapping and brand tone extraction.

### Website Step (`WebsiteStep.tsx`)
`WebsiteStep` handles URL normalization (`fixUrlFormat`), pre-existing analysis retrieval (`fetchLastAnalysis`), and a 7-stage progress modal that tracks crawling, content extraction, and tone evaluation `[frontend/src/components/OnboardingWizard/WebsiteStep.tsx:95-103]().`

### Business Description Step (`BusinessDescriptionStep.tsx`)
If a user lacks a live website or prefers manual entry, `BusinessDescriptionStep` captures a textual business summary, template selection (`blog`, `profile`, `shop`), geographic scope, and audience type `[frontend/src/components/OnboardingWizard/BusinessDescriptionStep.tsx:63-81]().`

```mermaid
title "Website Intake to Backend Persistence Mapping"
graph TD
    subcode ["Code Entity Space"]
    WS["WebsiteStep.tsx:74"]
    BS["BusinessDescriptionStep.tsx:62"]
    BA["businessInfoApi.saveBusinessInfo():126"]
    OC["onboardingCache.saveStepData():131"]
    end

    subnl ["Natural Language Space"]
    UserURL["User Enters Website URL"] --> WS
    WS -->|Crawl & Analyze| CrawlAPI["/api/onboarding/crawl"]
    UserManual["User Enters Business Summary"] --> BS
    BS -->|Payload Generation| BA
    BA -->|DB Write| DB[("Tenant SQLite Database")]
    BA -->|Cache Update| OC
```

Sources: `frontend/src/components/OnboardingWizard/WebsiteStep.tsx`, `frontend/src/components/OnboardingWizard/BusinessDescriptionStep.tsx`

---

## 3. Research & Competitor Analysis Step

The research phase identifies industry competitors, parses sitemaps, and extracts domain authority signals to ground subsequent SEO and content generation strategies.

* **Component**: `CompetitorAnalysisStep.tsx`
* **Data Flow**: Collects competitor URLs and research summaries via `competitorDataCollector` refs `[frontend/src/components/OnboardingWizard/Wizard.tsx:121-142]()`.
* **Validation**: Requires at least one valid competitor or sitemap analysis structure to unlock the next phase `[frontend/src/components/OnboardingWizard/Wizard.tsx:94-95]()`.

Sources: `frontend/src/components/OnboardingWizard/CompetitorAnalysisStep.tsx`, `frontend/src/components/OnboardingWizard/Wizard.tsx`

---

## 4. Personalization & Brand Brain Step

The Personalization step generates core platform personas, brand avatars, and custom voice clones. It uses specialized sub-components like `VoiceAvatarPlaceholder.tsx` and `TestPersonaModal.tsx`.

```mermaid
title "Voice & Avatar Personalization Pipeline"
graph TD
    subcode ["Code Entity Space"]
    VAP["VoiceAvatarPlaceholder.tsx:70"]
    CVC["createVoiceClone():194"]
    GBA["generateBrandAvatar():42"]
    API["apiClient.post('/onboarding/assets/generate-avatar')"]
    end

    subnl ["Natural Language Space"]
    RecordVoice["User Records Audio Sample"] --> VAP
    VAP -->|FormData Submission| CVC
    CVC -->|Neural Training & Synthesis| VoiceModel[("Custom Voice Model")]
    
    PromptInput["User Enters Avatar Prompt"] --> GBA
    GBA --> API
    API -->|Image Generation| AvatarModel[("Brand Avatar Asset")]
```

### Voice Cloning & Avatar Generation APIs
* **`createVoiceClone`**: Uploads audio blob/file via `FormData`, specifying engines (`minimax` or `qwen3`), noise reduction, and language boosts `[frontend/src/api/brandAssets.ts:194-218]()`.
* **`generateBrandAvatar`**: Submits text prompts, style presets, and aspect ratios to generate brand avatar assets `[frontend/src/api/brandAssets.ts:42-59]()`.

Sources: `frontend/src/components/OnboardingWizard/PersonalizationStep/components/VoiceAvatarPlaceholder.tsx`, `frontend/src/api/brandAssets.ts`

---

## 5. Integrations & API Keys Steps

The final active wizard steps connect external analytics and publishing platforms (Google Search Console, Bing, WordPress, Wix, LinkedIn) and configure LLM API keys.

* **Integrations Section (`WebsiteIntegrationsSection.tsx`)**: Consolidates OAuth state across WordPress, Wix, Bing, and GSC. Automatically updates `connectedPlatforms` and invalidates cached analytics upon connection changes `[frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx:61-125]()`.
* **API Key Step (`ApiKeyStep.tsx`)**: Captures user-supplied provider keys (OpenAI, Anthropic, Gemini) for tenant-level request injection.

```mermaid
title "Platform Integration & OAuth Sync Architecture"
graph TD
    subcode ["Code Entity Space"]
    WIS["WebsiteIntegrationsSection.tsx:61"]
    GSC["useGSCConnection():67"]
    WPS["useWordPressOAuth():69"]
    BING["useBingOAuth():70"]
    WIX["useWixConnection():71"]
    CACHE["cachedAnalyticsAPI.invalidateAll():75"]
    end

    subnl ["Natural Language Space"]
    UserConnect["User Connects Platform"] --> WIS
    WIS --> GSC
    WIS --> WPS
    WIS --> BING
    WIS --> WIX
    GSC & WPS & BING & WIX -->|Connection State Active| UpdateState["Set Connected Platforms Array"]
    UpdateState --> CACHE
```

Sources: `frontend/src/components/OnboardingWizard/WebsiteStep/components/WebsiteIntegrationsSection.tsx`, `frontend/src/components/OnboardingWizard/ApiKeyStep.tsx`

---

# Page: Onboarding Backend Services

# Onboarding Backend Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alwrity_utils/onboarding_manager.py](backend/alwrity_utils/onboarding_manager.py)
- [backend/api/content_planning/api/routes/monitoring.py](backend/api/content_planning/api/routes/monitoring.py)
- [backend/api/content_planning/docs/ENHANCED_STRATEGY_SERVICE.py](backend/api/content_planning/docs/ENHANCED_STRATEGY_SERVICE.py)
- [backend/api/content_planning/services/content_strategy/onboarding/data_integration.py](backend/api/content_planning/services/content_strategy/onboarding/data_integration.py)
- [backend/api/facebook_writer/routers/facebook_router.py](backend/api/facebook_writer/routers/facebook_router.py)
- [backend/api/onboarding_endpoints.py](backend/api/onboarding_endpoints.py)
- [backend/api/onboarding_utils/api_key_management_service.py](backend/api/onboarding_utils/api_key_management_service.py)
- [backend/api/onboarding_utils/endpoint_models.py](backend/api/onboarding_utils/endpoint_models.py)
- [backend/api/onboarding_utils/endpoints_config_data.py](backend/api/onboarding_utils/endpoints_config_data.py)
- [backend/api/onboarding_utils/endpoints_core.py](backend/api/onboarding_utils/endpoints_core.py)
- [backend/api/onboarding_utils/onboarding_completion_service.py](backend/api/onboarding_utils/onboarding_completion_service.py)
- [backend/api/onboarding_utils/onboarding_control_service.py](backend/api/onboarding_utils/onboarding_control_service.py)
- [backend/api/onboarding_utils/onboarding_task_scheduler.py](backend/api/onboarding_utils/onboarding_task_scheduler.py)
- [backend/api/onboarding_utils/step3_routes.py](backend/api/onboarding_utils/step3_routes.py)
- [backend/api/onboarding_utils/step4_asset_routes.py](backend/api/onboarding_utils/step4_asset_routes.py)
- [backend/api/onboarding_utils/step4_persona_routes.py](backend/api/onboarding_utils/step4_persona_routes.py)
- [backend/api/onboarding_utils/step_management_service.py](backend/api/onboarding_utils/step_management_service.py)
- [backend/api/onboarding_utils/website_automation_service.py](backend/api/onboarding_utils/website_automation_service.py)
- [backend/models/user_website_request.py](backend/models/user_website_request.py)
- [backend/regression_onboarding_completion_service.py](backend/regression_onboarding_completion_service.py)
- [backend/routers/platform_analytics.py](backend/routers/platform_analytics.py)
- [backend/services/comprehensive_user_data_cache_service.py](backend/services/comprehensive_user_data_cache_service.py)
- [backend/services/integrations/wix/auth.py](backend/services/integrations/wix/auth.py)
- [backend/services/integrations/wordpress_oauth_content.py](backend/services/integrations/wordpress_oauth_content.py)
- [backend/services/integrations/wordpress_publisher.py](backend/services/integrations/wordpress_publisher.py)
- [backend/services/llm_providers/gemini_provider.py](backend/services/llm_providers/gemini_provider.py)
- [backend/services/onboarding/website_automation_service.py](backend/services/onboarding/website_automation_service.py)
- [backend/services/onboarding/website_intake_service.py](backend/services/onboarding/website_intake_service.py)
- [backend/services/onboarding/website_style_service.py](backend/services/onboarding/website_style_service.py)
- [backend/services/user_website_service.py](backend/services/user_website_service.py)
- [frontend/public/favicon.ico](frontend/public/favicon.ico)
- [frontend/src/components/OnboardingWizard/CompetitorAnalysisStep.tsx](frontend/src/components/OnboardingWizard/CompetitorAnalysisStep.tsx)
- [frontend/src/components/OnboardingWizard/WebsiteStep/components/AnalysisProgressDisplay.tsx](frontend/src/components/OnboardingWizard/WebsiteStep/components/AnalysisProgressDisplay.tsx)
- [frontend/src/components/OnboardingWizard/common/WizardNavigation.tsx](frontend/src/components/OnboardingWizard/common/WizardNavigation.tsx)
- [frontend/src/components/shared/AIInsightsPanel.tsx](frontend/src/components/shared/AIInsightsPanel.tsx)
- [frontend/src/components/shared/BingToolbar.tsx](frontend/src/components/shared/BingToolbar.tsx)
- [frontend/src/components/shared/CannibalizationAlertsPanel.tsx](frontend/src/components/shared/CannibalizationAlertsPanel.tsx)
- [frontend/src/components/shared/ContentBriefDialog.tsx](frontend/src/components/shared/ContentBriefDialog.tsx)
- [frontend/src/components/shared/MetricsCard.tsx](frontend/src/components/shared/MetricsCard.tsx)
- [frontend/src/components/shared/PlatformAnalytics.tsx](frontend/src/components/shared/PlatformAnalytics.tsx)
- [frontend/src/hooks/usePersonaPolling.ts](frontend/src/hooks/usePersonaPolling.ts)

</details>



### Purpose and Scope
This page documents the backend services, routing infrastructure, persistence layers, and automation pipelines powering ALwrity's onboarding wizard (Steps 1 through 6). The onboarding system collects business descriptions, crawls user websites, records competitor intelligence, verifies platform integrations, configures API keys, and synthesizes a brand persona brain. It transitions raw user input into a persistent canonical profile stored via SQLAlchemy and flat-file agent context stores.

---

## 1. Modular Routing Architecture
The onboarding backend API is partitioned into modular sub-packages within `backend/api/onboarding_utils/` and re-exported through a stable interface module at `backend/api/onboarding_endpoints.py`. This separation prevents code monoliths and isolates distinct concerns such as step management, configuration, asset generation, and persona creation.

```mermaid
graph TD
    Client["Frontend Wizard Client"] -->|HTTP POST/GET| ReexportRouter["backend/api/onboarding_endpoints.py"]
    ReexportRouter --> CoreRoutes["endpoints_core.py"]
    ReexportRouter --> MgmtRoutes["endpoints_management.py"]
    ReexportRouter --> ConfigRoutes["endpoints_config_data.py"]
    ReexportRouter --> AssetRoutes["step4_asset_routes.py"]
    ReexportRouter --> PersonaRoutes["step4_persona_routes.py"]
    
    CoreRoutes -->|Status & Health| ProgressSvc["OnboardingProgressService"]
    MgmtRoutes -->|State Transitions| StepSvc["StepManagementService"]
    ConfigRoutes -->|Data Ingestion| DB["PostgreSQL / SQLite DB Session"]
    AssetRoutes -->|Media Generation| ContentAsset["ContentAsset Model"]
    PersonaRoutes -->|AI Persona Gen| CorePersona["CorePersonaService"]

    sub-title["Natural Language to Code Entity Mapping"]
    classDef codeclass fill:#f9f,stroke:#333,stroke-width:2px;
```
*Diagram 1: Onboarding Routing Architecture bridging API entrypoints to concrete service implementations.*

Sources: `backend/api/onboarding_endpoints.py:1-62]`, `backend/api/onboarding_utils/endpoints_core.py:11-30]`, `backend/api/onboarding_utils/step4_asset_routes.py:48-49]`

---

## 2. Step Management & Progress Persistence
Step operations and progress tracking are managed by `StepManagementService` and `OnboardingProgressService`. These services handle session initialization, step validation, and database synchronization across multi-tenant user boundaries.

### Implementation Details
* `StepManagementService._get_or_create_session()` queries or initializes an `OnboardingSession` record linked to the user identifier [backend/api/onboarding_utils/step_management_service.py:25-43]().
* Data payloads for specific steps (such as website analysis or API keys) are validated against database models (`APIKey`, `WebsiteAnalysis`, `ResearchPreferences`, `PersonaData`) before being committed [backend/api/onboarding_utils/step_management_service.py:45-144]().
* Successful step completions trigger a parallel sync to `AgentFlatContextStore` for low-latency agent prompt construction [backend/api/onboarding_utils/step_management_service.py:146-155]().

```mermaid
sequenceDiagram
    participant Client as Frontend Wizard
    participant Router as endpoints_management.py
    participant Svc as StepManagementService
    participant DB as SQLAlchemy Session
    participant FlatStore as AgentFlatContextStore

    Client->>Router: POST /onboarding/step/{step_number}/complete
    Router->>Svc: _save_website_analysis() / _save_api_key()
    Svc->>DB: Query/Upsert OnboardingSession & WebsiteAnalysis
    DB-->>Svc: Commit Success
    Svc->>FlatStore: Persist canonical snapshot (JSON)
    FlatStore-->>Svc: Write Complete
    Svc-->>Router: Return step validation status
    Router-->>Client: 200 OK (Progress updated)
```
*Diagram 2: Sequence flow of step data persistence and agent flat-context updating.*

Sources: `backend/api/onboarding_utils/step_management_service.py:19-155]`, `backend/api/onboarding_utils/endpoints_management.py:20-27]`

---

## 3. Website Intake & Automation Services
The website intake and automation pipeline inspects user-provided domains, extracts writing styles, metadata, and social media presence, and feeds structured insights into subsequent planning steps.

### Key Components
* **Website Intake Service**: Extracts raw HTML, meta tags, and structured text from target URLs via `services/onboarding/website_intake_service.py`.
* **Website Automation Service**: Executes automated crawling routines and parses sitemaps using `backend/api/onboarding_utils/website_automation_service.py`.
* **Normalized Persistence**: Crawl payloads are scrubbed, normalized (e.g., standardizing social media URLs), and mapped onto columns in the `WebsiteAnalysis` table [backend/api/onboarding_utils/step_management_service.py:74-128]().

Sources: `backend/api/onboarding_utils/step_management_service.py:74-128]`, `backend/services/onboarding/website_intake_service.py:1-40]`

---

## 4. API Key Management
Step 1 of the onboarding wizard requires users to supply or verify provider API keys (such as Gemini, OpenAI, or Anthropic).

### Mechanisms
* Keys are processed through `api_key_management_service.py` and stored securely using the `APIKey` SQLAlchemy model, linked via `session_id` [backend/api/onboarding_utils/step_management_service.py:45-73]().
* Validation routines test keys against target LLM providers using strict error handling (e.g., checking for `AIza` prefixes for Gemini keys) [backend/services/llm_providers/gemini_provider.py:97-111]().
* Validated keys populate the runtime tenant context via `user_api_keys` injection middleware [backend/api/onboarding_utils/step4_persona_routes.py:25-26]().

Sources: `backend/api/onboarding_utils/step_management_service.py:45-73]`, `backend/services/llm_providers/gemini_provider.py:97-111]`, `backend/api/onboarding_utils/api_key_management_service.py:1-30]`

---

## 5. Onboarding Completion Service & Task Scheduling
Once all required steps (1 through 5) are completed, `OnboardingCompletionService` finalizes the session and provisions background tasks.

### Execution Workflow
1. **Validation Check**: `_validate_required_steps_database()` verifies that records exist for steps 1 through 5 [backend/api/onboarding_utils/onboarding_completion_service.py:134-140]().
2. **Persona Generation Trigger**: Automatically invokes `_generate_persona_from_onboarding()` to establish the brand persona brain [backend/api/onboarding_utils/onboarding_completion_service.py:144-144]().
3. **Progress Mark**: Calls `ProgressService.complete_onboarding()` to mark the session as finished [backend/api/onboarding_utils/onboarding_completion_service.py:146-148]().
4. **Environment Initialization**: Instantiates `ProgressiveSetupService` within a transactional database session to initialize user workspaces and schedule initial background intelligence jobs [backend/api/onboarding_utils/onboarding_completion_service.py:150-168]().

Sources: `backend/api/onboarding_utils/onboarding_completion_service.py:26-168]`, `backend/api/onboarding_utils/onboarding_task_scheduler.py:1-40]`

---

## 6. Data Integration & Canonical Profile Synthesis
Downstream content strategy services rely on unified profile data consolidated by `OnboardingDataIntegrationService`.

### Synthesis Logic
* **Sync Integration**: `get_integrated_data_sync()` gathers records from `WebsiteAnalysis`, `ResearchPreferences`, `APIKey`, `OnboardingSession`, `PersonaData`, `CompetitorAnalysis`, and `DeepCompetitorAnalysis` [backend/api/content_planning/services/content_strategy/onboarding/data_integration.py:57-70]().
* **Canonical Profile Caching**: Builds or retrieves an existing `OnboardingDataIntegration` canonical profile record to prevent redundant recomputations across strategy builders, keyword gap analysis, and calendar generation [backend/api/content_planning/services/content_strategy/onboarding/data_integration.py:75-90]().
* **Data Quality Assessment**: Computes completeness and freshness scores (`_assess_data_quality`) to fail fast if critical onboarding artifacts are missing [backend/api/content_planning/services/content_strategy/onboarding/data_integration.py:93-136]().

Sources: `backend/api/content_planning/services/content_strategy/onboarding/data_integration.py:50-140]`

---

# Page: Persona & Brand Voice

# Persona & Brand Voice

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/persona.py](backend/api/persona.py)
- [backend/api/persona_routes.py](backend/api/persona_routes.py)
- [backend/models/persona_models.py](backend/models/persona_models.py)
- [backend/services/persona_analysis_service.py](backend/services/persona_analysis_service.py)
- [backend/services/persona_data_service.py](backend/services/persona_data_service.py)
- [frontend/src/api/persona.ts](frontend/src/api/persona.ts)
- [frontend/src/components/FacebookWriter/FacebookWriter.tsx](frontend/src/components/FacebookWriter/FacebookWriter.tsx)
- [frontend/src/components/FacebookWriter/RegisterFacebookActionsEnhanced.tsx](frontend/src/components/FacebookWriter/RegisterFacebookActionsEnhanced.tsx)
- [frontend/src/components/LinkedInWriter/RegisterLinkedInActionsEnhanced.tsx](frontend/src/components/LinkedInWriter/RegisterLinkedInActionsEnhanced.tsx)
- [frontend/src/components/LinkedInWriter/components/CopilotActions.tsx](frontend/src/components/LinkedInWriter/components/CopilotActions.tsx)
- [frontend/src/components/OnboardingWizard/PersonaStep/PersonaPreviewSection.tsx](frontend/src/components/OnboardingWizard/PersonaStep/PersonaPreviewSection.tsx)
- [frontend/src/components/OnboardingWizard/PersonaStep/sections/CorePersonaDisplay.tsx](frontend/src/components/OnboardingWizard/PersonaStep/sections/CorePersonaDisplay.tsx)
- [frontend/src/components/OnboardingWizard/PersonaStep/sections/HowWeBuiltThisPersona.tsx](frontend/src/components/OnboardingWizard/PersonaStep/sections/HowWeBuiltThisPersona.tsx)
- [frontend/src/components/OnboardingWizard/PersonalizationStep.tsx](frontend/src/components/OnboardingWizard/PersonalizationStep.tsx)
- [frontend/src/components/TextEditor/ContentPreviewHeaderComponents/MainContentPreviewHeader.tsx](frontend/src/components/TextEditor/ContentPreviewHeaderComponents/MainContentPreviewHeader.tsx)
- [frontend/src/components/shared/CopilotKit/IntegrationExample.tsx](frontend/src/components/shared/CopilotKit/IntegrationExample.tsx)
- [frontend/src/components/shared/CopilotKit/PlatformPersonaChat.tsx](frontend/src/components/shared/CopilotKit/PlatformPersonaChat.tsx)
- [frontend/src/components/shared/CopilotKit/index.ts](frontend/src/components/shared/CopilotKit/index.ts)
- [frontend/src/components/shared/PersonaContext/PlatformPersonaProvider.tsx](frontend/src/components/shared/PersonaContext/PlatformPersonaProvider.tsx)
- [frontend/src/components/shared/PersonaContext/index.ts](frontend/src/components/shared/PersonaContext/index.ts)

</details>



## Purpose and Scope
The Persona & Brand Voice system (Onboarding Step 4 / Personalization) serves as the foundational "AI brain" that grounds all content generation across ALwrity studios (Blog Writer, LinkedIn Studio, Facebook Writer, Podcast Maker, etc.). It analyzes user onboarding data—such as website scrapes, business descriptions, and research preferences—to synthesize a unified **Core Persona** and platform-specific **Platform Adaptations**. This page details the backend persona generation services (`persona_analysis_service.py`), linguistic analyzers, frontend preview UI components, and the CopilotKit context injection layer that ensures all AI-assisted writing strictly mirrors the user's authentic brand voice.

---

## 1. Backend Persona Generation & API Services

The backend persona architecture coordinates data collection, LLM analysis via Gemini structured outputs, and database persistence. It is managed primarily by `PersonaAnalysisService`, which implements a lazy-loaded singleton pattern to avoid heavy startup overhead in feature-limited deployment modes.

```mermaid
graph TD
    A["UserOnboardingData"] --> B["PersonaAnalysisService.generate_persona_from_onboarding"]
    B --> C["CorePersonaService.generate_core_persona"]
    C --> D["CorePersonaService.generate_platform_adaptations"]
    D --> E["PersonaAnalysisService._save_persona_to_db"]
    E --> F["FastAPI Router /api/personas/generate"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for backend persona generation.*

### Key Backend Entities & Routes
* **`PersonaAnalysisService` (`backend/services/persona_analysis_service.py:28-132`)**: Implements the singleton `__new__` lifecycle and `_ensure_heavy_init()` lazy loader. Coordinates core persona synthesis and platform adaptation routines.
* **FastAPI Endpoints (`backend/api/persona_routes.py:44-127`)**: Exposes REST endpoints under `/api/personas` including `generate_persona_endpoint`, `get_user_personas_endpoint`, and `get_platform_persona_endpoint`.
* **Frontend API Client (`frontend/src/api/persona.ts:108-118`)**: Provides asynchronous wrappers (`generateWritingPersona`, `getUserPersonas`, `getPlatformPersona`) for consuming backend persona routes.

Sources: `backend/services/persona_analysis_service.py:28-132`, `backend/api/persona_routes.py:44-127`, `frontend/src/api/persona.ts:108-118`

---

## 2. Linguistic Analyzer & Data Sufficiency Scoring

The linguistic analyzer parses lexical features, sentence structure metrics, and rhetorical devices from scraped user content. The generated output includes verifiable evidence citations and quality metrics.

```mermaid
graph TD
    A["WebsiteScrapesAndResearch"] --> B["OnboardingDataCollector.collect_onboarding_data"]
    B --> C["CorePersonaService.generate_core_persona"]
    C --> D["CorePersonaDisplay Component"]
    C --> E["HowWeBuiltThisPersona Component"]
    D --> F["Evidence Citations & Go-To Phrases"]
    E --> G["Deterministic Completeness & Gaps"]
```
*Figure 2: Data flow from raw text intelligence to UI linguistic fingerprint display.*

### Linguistic Components & Metrics
* **Core Persona Display (`frontend/src/components/OnboardingWizard/PersonaStep/sections/CorePersonaDisplay.tsx:42-118`)**: Renders brand identity, voice name, archetype, and core beliefs. It resolves LLM-supplied evidence citations (`evidence_citation`) and fallback verbatim phrases (`resolvedGoToPhrases`).
* **Merged Quality & Evidence Accordion (`frontend/src/components/OnboardingWizard/PersonaStep/sections/HowWeBuiltThisPersona.tsx:51-169`)**: Combines output quality metrics, confidence scoring bands (`confidenceTone`), and missing-data gap derivation (`deriveGaps`) into a unified UI section.

Sources: `frontend/src/components/OnboardingWizard/PersonaStep/sections/CorePersonaDisplay.tsx:42-118`, `frontend/src/components/OnboardingWizard/PersonaStep/sections/HowWeBuiltThisPersona.tsx:51-169`

---

## 3. Platform Persona Adaptation Layer

Platform personas extend the core writing style with channel-specific constraints (e.g., character limits, hashtag strategies, optimal posting frequency, and formatting rules).

### Context Provider & CopilotKit Bridge
* **`PlatformPersonaProvider` (`frontend/src/components/shared/PersonaContext/PlatformPersonaProvider.tsx:21-137`)**: Supplies React Context with `corePersona`, `platformPersona`, and default fallback configurations (such as `LINKEDIN_DEFAULT_CORE_PERSONA` and `LINKEDIN_DEFAULT_PLATFORM_PERSONA`) when API data is loading or offline.
* **`PersonaCopilotInjector` (`frontend/src/components/shared/PersonaContext/PlatformPersonaProvider.tsx:167-195`)**: Acts as an internal bridge that takes resolved persona state and injects it into the CopilotKit ecosystem using `useCopilotReadable`.

Sources: `frontend/src/components/shared/PersonaContext/PlatformPersonaProvider.tsx:21-137`, `frontend/src/components/shared/PersonaContext/PlatformPersonaProvider.tsx:167-195`

---

## 4. Persona Step UI & Interactive Preview

Onboarding Step 4 (`PersonalizationStep.tsx`) orchestrates the user-facing generation workflow, tabbed personalization (text, image, audio), and interactive preview accordions.

```mermaid
graph TD
    A["PersonalizationStep.tsx"] --> B["PersonaPreviewSection.tsx"]
    B --> C["CorePersonaDisplay.tsx"]
    B --> D["PlatformPersonaDisplay.tsx"]
    B --> E["HowWeBuiltThisPersona.tsx"]
    A --> F["BrandAvatarStudio.tsx"]
    A --> G["TestPersonaModal.tsx"]
```
*Figure 3: Component hierarchy for the personalization and persona preview step.*

### Key UI Modules
* **Personalization Container (`frontend/src/components/OnboardingWizard/PersonalizationStep.tsx:63-172`)**: Manages generation states (`isGenerating`, `generationStep`), asset checking (`checkAssetStatus`), session-persisted modal triggers (`TEST_DRIVE_SEEN_KEY`), and tab switching.
* **Preview Section (`frontend/src/components/OnboardingWizard/PersonaStep/PersonaPreviewSection.tsx:35-103`)**: Controls accordion expansion arrays (`expandedAccordion`), global "Expand all / Collapse all" button groups, and fade transitions for generated personas.

Sources: `frontend/src/components/OnboardingWizard/PersonalizationStep.tsx:63-172`, `frontend/src/components/OnboardingWizard/PersonaStep/PersonaPreviewSection.tsx:35-103`

---

## 5. Persona Chat Context & CopilotKit Integration

The chat integration allows users to converse with an AI assistant that dynamically adopts their brand persona and platform optimization rules.

```mermaid
graph TD
    A["PlatformPersonaProvider"] --> B["PlatformPersonaChat.tsx"]
    B --> C["getPlatformChatConfig"]
    B --> D["generateEnhancedSystemMessage"]
    D --> E["CopilotSidebar Rendering"]
    E --> F["Persona-Aware Content Suggestions"]
```
*Figure 4: Integration flow for persona-aware conversational assistance.*

### Chat Context Mechanisms
* **Platform Chat Config (`frontend/src/components/shared/CopilotKit/PlatformPersonaChat.tsx:13-107`)**: Constructs dynamic system messages, placeholders, and welcome greetings incorporating the user's `persona_name`, `archetype`, and `linguistic_fingerprint`.
* **Enhanced System Message Generator (`frontend/src/components/shared/CopilotKit/PlatformPersonaChat.tsx:56-107`)**: Builds strict formatting guidelines instructing the LLM to match sentence length, active/passive voice ratios, go-to vocabulary, and platform-specific constraints.
* **Integration Examples (`frontend/src/components/shared/CopilotKit/IntegrationExample.tsx:144-180`)**: Demonstrates practical embedding patterns across LinkedIn, Facebook, and Instagram content editors.

Sources: `frontend/src/components/shared/CopilotKit/PlatformPersonaChat.tsx:13-107`, `frontend/src/components/shared/CopilotKit/PlatformPersonaChat.tsx:160-167`, `frontend/src/components/shared/CopilotKit/IntegrationExample.tsx:144-180`

---

# Page: Content Creation Studios

# Content Creation Studios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/blog_writer/router.py](backend/api/blog_writer/router.py)
- [backend/api/blog_writer/seo_analysis.py](backend/api/blog_writer/seo_analysis.py)
- [backend/api/blog_writer/task_manager.py](backend/api/blog_writer/task_manager.py)
- [backend/api/podcast/handlers/research.py](backend/api/podcast/handlers/research.py)
- [backend/api/podcast/handlers/script.py](backend/api/podcast/handlers/script.py)
- [backend/api/podcast/models.py](backend/api/podcast/models.py)
- [backend/models/blog_models.py](backend/models/blog_models.py)
- [backend/services/blog_writer/core/blog_writer_service.py](backend/services/blog_writer/core/blog_writer_service.py)
- [backend/services/blog_writer/research/research_service.py](backend/services/blog_writer/research/research_service.py)
- [backend/services/blog_writer/seo/blog_seo_metadata_generator.py](backend/services/blog_writer/seo/blog_seo_metadata_generator.py)
- [backend/services/llm_providers/gemini_grounded_provider.py](backend/services/llm_providers/gemini_grounded_provider.py)
- [frontend/src/components/BlogWriter/BlogWriter.tsx](frontend/src/components/BlogWriter/BlogWriter.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/CoreMetadataTab.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/CoreMetadataTab.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/PreviewCard.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/PreviewCard.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/SocialMediaTab.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/SocialMediaTab.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/StructuredDataTab.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/StructuredDataTab.tsx)
- [frontend/src/components/BlogWriter/SEOAnalysisModal.tsx](frontend/src/components/BlogWriter/SEOAnalysisModal.tsx)
- [frontend/src/components/BlogWriter/SEOMetadataModal.tsx](frontend/src/components/BlogWriter/SEOMetadataModal.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel.tsx](frontend/src/components/PodcastMaker/AnalysisPanel.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/EpisodeDetailsTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/EpisodeDetailsTab.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard.tsx](frontend/src/components/PodcastMaker/PodcastDashboard.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/Header.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/Header.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/ResearchSummary.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/ResearchSummary.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts](frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts)
- [frontend/src/components/PodcastMaker/PodcastDashboard/utils.ts](frontend/src/components/PodcastMaker/PodcastDashboard/utils.ts)
- [frontend/src/components/PodcastMaker/types.ts](frontend/src/components/PodcastMaker/types.ts)
- [frontend/src/hooks/usePodcastProjectState.ts](frontend/src/hooks/usePodcastProjectState.ts)
- [frontend/src/services/blogWriterApi.ts](frontend/src/services/blogWriterApi.ts)
- [frontend/src/services/podcastApi.ts](frontend/src/services/podcastApi.ts)

</details>



## Purpose and Scope
ALwrity provides a set of dedicated, user-facing content generation surfaces (studios) tailored for specific marketing and publishing channels. These studios orchestrate complex, multi-phase AI pipelines—ranging from automated research and outline generation to SEO analysis, multi-speaker script formatting, and media rendering. 

This parent page outlines the high-level architecture and data flows of the content studios. For deep technical specifications, implementation details, and step-by-step workflows, refer to the respective child pages.

---

## 6.1 Blog Writer
The Blog Writer studio manages the end-to-end long-form publishing pipeline: initial research, dynamic outline generation, section-by-section content drafting, SEO validation, and multi-platform publishing. Core UI orchestrations are handled by the main controller component [frontend/src/components/BlogWriter/BlogWriter.tsx:44-193] alongside specialized management hooks [frontend/src/components/BlogWriter/BlogWriter.tsx:65-111].

Key architectural components include:
* **Pipeline Phases**: Research gathering, outline refinement, content generation, and SEO review.
* **Interactive Modals**: Real-time diff previews [frontend/src/components/BlogWriter/BlogWriter.tsx:24], SEO metadata configuration [frontend/src/components/BlogWriter/BlogWriter.tsx:23], and deep SEO analysis modals [frontend/src/components/BlogWriter/BlogWriter.tsx:22].
* **Backend Services**: Asynchronous task runners and text generation engines orchestrating structured markdown output.

```mermaid
graph TD
    UI["BlogWriter" "frontend/src/components/BlogWriter/BlogWriter.tsx:44-193"] --> State["useBlogWriterState" "frontend/src/components/BlogWriter/BlogWriter.tsx:65-111"]
    State --> SEO["useSEOManager" "frontend/src/components/BlogWriter/BlogWriter.tsx:122-174"]
    SEO --> Modals["SEOAnalysisModal & SEOMetadataModal" "frontend/src/components/BlogWriter/BlogWriter.tsx:22-23"]
    State --> API["blogWriterApi" "frontend/src/services/blogWriterApi.ts"]
    API --> BackEnd["BlogWriterService" "backend/services/blog_writer/core/blog_writer_service.py"]
```
*Sources: [frontend/src/components/BlogWriter/BlogWriter.tsx:44-193](), [frontend/src/services/blogWriterApi.ts](), [backend/services/blog_writer/core/blog_writer_service.py]()*

For details, see [Blog Writer](#6.1).

---

## 6.2 Podcast Maker
The Podcast Maker studio provides an interface for producing audio and video podcasts. It guides users through project initialization, audience analysis, Exa-powered research [backend/api/podcast/handlers/research.py:132-176], script generation with multi-speaker scene lines [backend/api/podcast/handlers/script.py:55-170], and media rendering queues.

Project state is managed across persistence hooks [frontend/src/hooks/usePodcastProjectState.ts:15-66] and workflow state machines [frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts:19-76].

```mermaid
graph TD
    Dash["PodcastDashboard" "frontend/src/components/PodcastMaker/PodcastDashboard.tsx:25-61"] --> State["usePodcastProjectState" "frontend/src/hooks/usePodcastProjectState.ts:15-66"]
    Dash --> Workflow["usePodcastWorkflow" "frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts:19-76"]
    Workflow --> Api["podcastApi" "frontend/src/services/podcastApi.ts:1-1244"]
    Api --> ResEndpoint["podcast_research_exa" "backend/api/podcast/handlers/research.py:132-176"]
    Api --> ScriptEndpoint["generate_podcast_script" "backend/api/podcast/handlers/script.py:55-170"]
```
*Sources: [frontend/src/components/PodcastMaker/PodcastDashboard.tsx:25-61](), [frontend/src/hooks/usePodcastProjectState.ts:15-66](), [frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts:19-76](), [frontend/src/services/podcastApi.ts:1-1243](), [backend/api/podcast/handlers/research.py:132-176](), [backend/api/podcast/handlers/script.py:55-170]*

For details, see [Podcast Maker](#6.2) (including [Podcast Workflow: Create, Analyze, Research & Script](#6.2.1) and [Podcast Rendering: Avatars, B-Roll, Audio & Video](#6.2.2)).

---

## 6.3 LinkedIn Studio
LinkedIn Studio focuses on professional networking content, featuring a specialized content editor, prompt generators for posts, articles, carousels, and video scripts, as well as a 7-phase profile optimization growth engine and Unipile-backed publishing pipelines.

For details, see [LinkedIn Studio](#6.3) (including [LinkedIn Content Generation & Editor](#6.3.1), [LinkedIn Profile Optimization & Growth Engine](#6.3.2), and [LinkedIn Publishing & Post Analytics](#6.3.3)).

---

## 6.4 Story Writer, YouTube Studio, Facebook Writer & Campaign/Product Marketing
ALwrity also supports auxiliary content surfaces optimized for alternative media formats and distribution networks:
* **Story Writer**: Handles creative narrative generation and media attachment services.
* **YouTube Studio**: Manages video metadata, channel handlers, and OAuth publishing integrations.
* **Facebook Writer**: Provides specialized social copy generation services.
* **Campaign & Product Marketing**: Offers campaign creators and hooks for product positioning assets.

For details, see [Story Writer, YouTube Studio, Facebook Writer & Campaign/Product Marketing](#6.4).

---

# Page: Blog Writer

# Blog Writer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/blog_writer/router.py](backend/api/blog_writer/router.py)
- [backend/api/blog_writer/seo_analysis.py](backend/api/blog_writer/seo_analysis.py)
- [backend/api/blog_writer/task_manager.py](backend/api/blog_writer/task_manager.py)
- [backend/image_studio_images/img_Modern_data_dashboard_style_illustration__spl_32bd67a8.png](backend/image_studio_images/img_Modern_data_dashboard_style_illustration__spl_32bd67a8.png)
- [backend/models/blog_models.py](backend/models/blog_models.py)
- [backend/services/blog_writer/core/blog_writer_service.py](backend/services/blog_writer/core/blog_writer_service.py)
- [backend/services/blog_writer/research/research_service.py](backend/services/blog_writer/research/research_service.py)
- [backend/services/blog_writer/seo/blog_seo_metadata_generator.py](backend/services/blog_writer/seo/blog_seo_metadata_generator.py)
- [backend/services/llm_providers/gemini_grounded_provider.py](backend/services/llm_providers/gemini_grounded_provider.py)
- [frontend/.npmrc](frontend/.npmrc)
- [frontend/build/manifest.json](frontend/build/manifest.json)
- [frontend/build/robots.txt](frontend/build/robots.txt)
- [frontend/src/components/BlogWriter/BlogWriter.tsx](frontend/src/components/BlogWriter/BlogWriter.tsx)
- [frontend/src/components/BlogWriter/BlogWriterLanding.tsx](frontend/src/components/BlogWriter/BlogWriterLanding.tsx)
- [frontend/src/components/BlogWriter/BlogWriterUtils/useBlogWriterCopilotActions.ts](frontend/src/components/BlogWriter/BlogWriterUtils/useBlogWriterCopilotActions.ts)
- [frontend/src/components/BlogWriter/EnhancedOutlineEditor.tsx](frontend/src/components/BlogWriter/EnhancedOutlineEditor.tsx)
- [frontend/src/components/BlogWriter/KeywordInputForm.tsx](frontend/src/components/BlogWriter/KeywordInputForm.tsx)
- [frontend/src/components/BlogWriter/OutlineGenerator.tsx](frontend/src/components/BlogWriter/OutlineGenerator.tsx)
- [frontend/src/components/BlogWriter/OutlineProgressModal.tsx](frontend/src/components/BlogWriter/OutlineProgressModal.tsx)
- [frontend/src/components/BlogWriter/ResearchAction.tsx](frontend/src/components/BlogWriter/ResearchAction.tsx)
- [frontend/src/components/BlogWriter/ResearchPollingHandler.tsx](frontend/src/components/BlogWriter/ResearchPollingHandler.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/CoreMetadataTab.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/CoreMetadataTab.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/PreviewCard.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/PreviewCard.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/SocialMediaTab.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/SocialMediaTab.tsx)
- [frontend/src/components/BlogWriter/SEO/MetadataDisplay/StructuredDataTab.tsx](frontend/src/components/BlogWriter/SEO/MetadataDisplay/StructuredDataTab.tsx)
- [frontend/src/components/BlogWriter/SEOAnalysisModal.tsx](frontend/src/components/BlogWriter/SEOAnalysisModal.tsx)
- [frontend/src/components/BlogWriter/SEOMetadataModal.tsx](frontend/src/components/BlogWriter/SEOMetadataModal.tsx)
- [frontend/src/components/BlogWriter/SuggestionsGenerator.tsx](frontend/src/components/BlogWriter/SuggestionsGenerator.tsx)
- [frontend/src/components/BlogWriter/WYSIWYG/BlogEditor.tsx](frontend/src/components/BlogWriter/WYSIWYG/BlogEditor.tsx)
- [frontend/src/components/BlogWriter/WYSIWYG/BlogSection.tsx](frontend/src/components/BlogWriter/WYSIWYG/BlogSection.tsx)
- [frontend/src/components/BlogWriter/WYSIWYG/BlogTextSelectionHandler.tsx](frontend/src/components/BlogWriter/WYSIWYG/BlogTextSelectionHandler.tsx)
- [frontend/src/hooks/useBlogWriterState.ts](frontend/src/hooks/useBlogWriterState.ts)
- [frontend/src/services/blogWriterApi.ts](frontend/src/services/blogWriterApi.ts)

</details>



## Purpose and Scope
The Blog Writer module is ALwrity's flagship content creation pipeline. It provides an end-to-end automated workflow taking users from initial keywords and research to structured outlines, AI-generated multi-section blog posts, advanced SEO analysis, metadata generation, and direct publishing. This document details the component architecture, state management lifecycle, frontend WYSIWYG editor implementation, SEO optimization modals, and backing backend services.

---

## 1. Pipeline Lifecycle & State Architecture

The Blog Writer follows a strict multi-phase pipeline: **Research → Outline Generation → Content Writing → SEO Analysis & Optimization → Publishing**. State is synchronized with `localStorage` and managed reactively via custom hooks [frontend/src/hooks/useBlogWriterState.ts:12-152]().

```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        A["User Keyword Input"] --> B["Research Phase"]
        B --> C["Outline Review & Refinement"]
        C --> D["Content Generation"]
        D --> E["WYSIWYG Editor & Refinements"]
        E --> F["SEO Analysis & Metadata"]
        F --> G["Publishing Target"]
    end

    subgraph "Code Entity Space"
        A --> H["KeywordInputForm.tsx"]
        B --> I["useBlogWriterState.ts / research_service.py"]
        C --> J["EnhancedOutlineEditor.tsx / OutlineGenerator.tsx"]
        D --> K["blogWriterApi.ts / blog_writer_service.py"]
        E --> L["BlogEditor.tsx / BlogSection.tsx"]
        F --> M["SEOProcessor / useSEOManager.ts"]
        G --> N["Publisher.tsx / backend publishers"]
    end
```
*Sources: [frontend/src/hooks/useBlogWriterState.ts:1-162](), [frontend/src/components/BlogWriter/BlogWriter.tsx:44-112](), [frontend/src/services/blogWriterApi.ts:1-75]()*

The primary orchestrator component, `BlogWriter`, manages component mounting,CopilotKit health checks, phase routing via `usePhaseNavigation`, and background polling handlers [frontend/src/components/BlogWriter/BlogWriter.tsx:44-193](). 

---

## 2. Research & Outline Generation Services

The research and outline phase parses user parameters into structured Pydantic models before dispatching requests to LLM or search provider connectors (Google Gemini grounding, Exa neural search, or Tavily).

### Pydantic Data Contracts
The backend defines explicit request/response schemas in `backend/models/blog_models.py`:
* `BlogResearchRequest`: Contains `keywords`, `topic`, `industry`, `target_audience`, `tone`, `word_count_target`, `persona`, and `ResearchConfig` [backend/models/blog_models.py:129-139]().
* `BlogOutlineSection`: Represents individual sections with `id`, `heading`, `subheadings`, `key_points`, `references`, `target_words`, and `keywords` [backend/models/blog_models.py:157-168]().
* `BlogOutlineResponse`: Returns title options, outline sections, source mapping statistics, and grounding insights [frontend/src/services/blogWriterApi.ts:136-145]().

### Outline Refinement & Progress Tracking
Users interact with outlines via `EnhancedOutlineEditor`, which exposes reordering, section addition, and AI-assisted rewriting [frontend/src/components/BlogWriter/EnhancedOutlineEditor.tsx:1-20](). Long-running background tasks (such as outline generation or multi-section streaming writes) report progress via `OutlineProgressModal`, mapping progress keywords to discrete stages (Analysis, Generation, Processing, Source Mapping, Optimization) [frontend/src/components/BlogWriter/OutlineProgressModal.tsx:25-101]().

```mermaid
sequenceDiagram
    participant UI as EnhancedOutlineEditor.tsx
    participant API as blogWriterApi.ts
    participant BE as blog_writer_service.py
    participant LLM as llm_text_gen

    UI->>API: generateOutline(BlogResearchResponse)
    API->>BE: POST /api/blog-writer/outline
    BE->>LLM: Request structured outline schema
    LLM-->>BE: Raw section headings & key points
    BE->>BE: Compute SourceMappingStats & GroundingInsights
    BE-->>API: BlogOutlineResponse
    API-->>UI: Set outline state & render sections
```
*Sources: [frontend/src/components/BlogWriter/EnhancedOutlineEditor.tsx:1-18](), [frontend/src/services/blogWriterApi.ts:136-145](), [backend/models/blog_models.py:170-178]()*

---

## 3. WYSIWYG Editor & Content Generation

Once the outline is confirmed, sections are compiled into the `BlogEditor` component [frontend/src/components/BlogWriter/WYSIWYG/BlogEditor.tsx:49-66](). It maintains state for individual sections, calculates live word counts and reading times, and tracks scroll position to highlight the active section on the Table of Contents sidebar (`OnThisPageNav`) [frontend/src/components/BlogWriter/WYSIWYG/BlogEditor.tsx:86-140]().

```mermaid
graph TD
    subgraph "WYSIWYG Architecture"
        A["BlogEditor.tsx"] --> B["EditorSidebar.tsx"]
        A --> C["OnThisPageNav.tsx"]
        A --> D["BlogSection.tsx"]
        D --> E["BlogTextSelectionHandler.tsx"]
        D --> F["HoverMenu.tsx"]
        D --> G["TextToSpeechButton.tsx"]
    end
```
*Sources: [frontend/src/components/BlogWriter/WYSIWYG/BlogEditor.tsx:1-20](), [frontend/src/components/BlogWriter/WYSIWYG/BlogSection.tsx:1-47]()*

### Section Editing & Formatting
`BlogSection` manages individual section states (`isEditing`, `isPreviewing`, `content`) [frontend/src/components/BlogWriter/WYSIWYG/BlogSection.tsx:64-77](). It hooks into `BlogTextSelectionHandler` to provide floating context actions (bold, italic, links, headings, blockquotes, code blocks) directly over highlighted text [frontend/src/components/BlogWriter/WYSIWYG/BlogSection.tsx:80-174](). Edits trigger immediate parent synchronization via `onContentUpdate` callbacks [frontend/src/components/BlogWriter/WYSIWYG/BlogSection.tsx:163]().

---

## 4. SEO Analysis, Metadata & Optimization Modals

The SEO phase utilizes `useSEOManager` to drive two critical optimization surfaces: the SEO Analysis Modal (`SEOAnalysisModal`) and the SEO Metadata Modal (`SEOMetadataModal`) [frontend/src/components/BlogWriter/BlogWriter.tsx:119-174]().

### SEO Analysis & Recommendation Workflow
`SEOAnalysis` evaluates overall scores, category breakdowns (Readability, Keyword Density, Structure, Authority), and produces actionable recommendations (`BlogSEOActionableRecommendation`) [frontend/src/services/blogWriterApi.ts:154-182](). Users can apply these recommendations automatically, which triggers `blogSEOApplyRecommendations` endpoints on the backend [frontend/src/services/blogWriterApi.ts:184-204]().

### Metadata Generation
`SEOMetadataModal` renders generated focus keywords, meta descriptions, title options, Open Graph tags, Twitter cards, and JSON-LD structured data schemas [frontend/src/services/blogWriterApi.ts:206-226](). Caching fingerprints (`computeMetadataFingerprint`) ensure that stale metadata is automatically discarded if the outline or selected title changes [frontend/src/hooks/useBlogWriterState.ts:31-37]().

---

## 5. Backend Services & API Flow

Backend operations are organized under `backend/api/blog_writer/` and `backend/services/blog_writer/`. 

* **Router**: `backend/api/blog_writer/router.py` exposes REST endpoints for research initialization, outline generation, section writing, and publishing integrations.
* **Core Service**: `backend/services/blog_writer/core/blog_writer_service.py` coordinates multi-step LLM calls, grounding metadata extraction, and continuity analysis.
* **Task Manager**: `backend/api/blog_writer/task_manager.py` handles asynchronous background polling (`TaskStatusResponse`) for long-running AI requests [frontend/src/services/blogWriterApi.ts:235-245]().

```mermaid
graph LR
    subgraph "FastAPI Backend Service Space"
        A["router.py"] --> B["blog_writer_service.py"]
        B --> C["research_service.py"]
        B --> D["blog_seo_metadata_generator.py"]
        B --> E["task_manager.py"]
        E --> F["Per-User SQLite Workspace DB"]
    end
```
*Sources: [frontend/src/services/blogWriterApi.ts:1-245]()*, *Backend Services Structure*

---
Sources:
- [frontend/src/components/BlogWriter/WYSIWYG/BlogEditor.tsx:1-176]()
- [frontend/src/hooks/useBlogWriterState.ts:1-162]()
- [frontend/src/components/BlogWriter/BlogWriter.tsx:1-193]()
- [frontend/src/components/BlogWriter/OutlineProgressModal.tsx:1-205]()
- [frontend/src/components/BlogWriter/EnhancedOutlineEditor.tsx:1-249]()
- [backend/models/blog_models.py:1-182]()
- [frontend/src/services/blogWriterApi.ts:1-245]()
- [frontend/src/components/BlogWriter/WYSIWYG/BlogSection.tsx:1-204]()

---

# Page: Podcast Maker

# Podcast Maker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/CHANGELOG.md](backend/CHANGELOG.md)
- [backend/api/podcast/handlers/dubbing.py](backend/api/podcast/handlers/dubbing.py)
- [backend/api/podcast/handlers/research.py](backend/api/podcast/handlers/research.py)
- [backend/api/podcast/handlers/script.py](backend/api/podcast/handlers/script.py)
- [backend/api/podcast/models.py](backend/api/podcast/models.py)
- [backend/api/podcast/router.py](backend/api/podcast/router.py)
- [backend/api/story_writer/routes/scene_animation.py](backend/api/story_writer/routes/scene_animation.py)
- [backend/api/story_writer/task_manager.py](backend/api/story_writer/task_manager.py)
- [backend/docs/AUTO_DUBBING.md](backend/docs/AUTO_DUBBING.md)
- [backend/services/__init__.py](backend/services/__init__.py)
- [backend/services/dubbing/__init__.py](backend/services/dubbing/__init__.py)
- [backend/services/translation/__init__.py](backend/services/translation/__init__.py)
- [backend/services/translation/base_translation.py](backend/services/translation/base_translation.py)
- [backend/services/translation/deepl_translator.py](backend/services/translation/deepl_translator.py)
- [frontend/src/components/PodcastMaker/AnalysisPanel.tsx](frontend/src/components/PodcastMaker/AnalysisPanel.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/EpisodeDetailsTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/EpisodeDetailsTab.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard.tsx](frontend/src/components/PodcastMaker/PodcastDashboard.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/Header.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/Header.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/ResearchSummary.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/ResearchSummary.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts](frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts)
- [frontend/src/components/PodcastMaker/PodcastDashboard/utils.ts](frontend/src/components/PodcastMaker/PodcastDashboard/utils.ts)
- [frontend/src/components/PodcastMaker/types.ts](frontend/src/components/PodcastMaker/types.ts)
- [frontend/src/hooks/usePodcastProjectState.ts](frontend/src/hooks/usePodcastProjectState.ts)
- [frontend/src/services/podcastApi.ts](frontend/src/services/podcastApi.ts)

</details>



## Purpose and Scope

The **Podcast Maker** module provides an end-to-end AI-powered studio environment for generating, researching, scripting, and rendering rich multimedia podcast episodes. It bridges user-facing React components—such as `PodcastDashboard` [frontend/src/components/PodcastMaker/PodcastDashboard.tsx:25-35]() and `AnalysisPanel` [frontend/src/components/PodcastMaker/AnalysisPanel.tsx:71-85]()—with robust FastAPI backend handlers coordinated by `router` [backend/api/podcast/router.py:18-32](). 

As a parent page, this document outlines the high-level podcast creation lifecycle and directs you to specialized child pages for deep technical mechanics.

```mermaid
graph TD
    UserIdea["User Idea & Input"] --> Dashboard["PodcastDashboard.tsx"]
    Dashboard --> CreateModal["CreateModal & Project Init"]
    CreateModal --> Analysis["AnalysisPanel.tsx"]
    Analysis --> Research["research.py (Exa Provider)"]
    Research --> ScriptGen["script.py (LLM & Scene Generation)"]
    ScriptGen --> RenderQueue["RenderQueue & Audio/Video Handlers"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: High-level Podcast Maker lifecycle bridging frontend state machines to backend REST handlers.*

Sources:
- `frontend/src/components/PodcastMaker/PodcastDashboard.tsx:25-35`
- `frontend/src/components/PodcastMaker/AnalysisPanel.tsx:71-85`
- `backend/api/podcast/router.py:18-32`

---

## 6.2.1 Podcast Workflow: Create, Analyze, Research & Script

The foundational phase of podcast creation manages project intake, parameter tuning, automated brand grounding via the `PodcastBible`, and deep research extraction. 

* **Project Creation & State Management**: Initial inputs, duration targets, speaker counts, and voice configuration knobs are captured in `PodcastDashboard` [frontend/src/components/PodcastMaker/PodcastDashboard.tsx:34-61]() and managed via `usePodcastWorkflow` [frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts:19-51]().
* **Analysis & Outline Generation**: The backend `podcast_analyze` handler processes ideas into structured audiences, keyword profiles, and episode structures. Users inspect and tweak these attributes through tabbed views in `AnalysisPanel` [frontend/src/components/PodcastMaker/AnalysisPanel.tsx:97-104]().
* **Exa Research Integration**: Research handlers (`podcast_research_exa`) query live web sources via `ExaResearchProvider` [backend/api/podcast/handlers/research.py:19-20](), extracting key facts, confidence metrics, and numeric signals [backend/api/podcast/handlers/research.py:132-141]().
* **Script Generation & Scene Structuring**: The script module (`generate_podcast_script`) compiles research insights, outline segments, and speaker lines into structured `PodcastScene` objects complete with `ttsHints` and chart data [backend/api/podcast/handlers/script.py:55-70]().
* **Cost Estimation**: Pre-flight cost calculation tracks expenses across analysis, gathering, writing, and production phases (`_build_research_cost_estimate`) [backend/api/podcast/handlers/research.py:62-68]().

For deep technical details, implementation steps, and payload specifications, see [Podcast Workflow: Create, Analyze, Research & Script](#6.2.1).

Sources:
- `frontend/src/components/PodcastMaker/PodcastDashboard.tsx:34-61`
- `frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts:19-51`
- `frontend/src/components/PodcastMaker/AnalysisPanel.tsx:97-104`
- `backend/api/podcast/handlers/research.py:19-141`
- `backend/api/podcast/handlers/script.py:55-70`

---

## 6.2.2 Podcast Rendering: Avatars, B-Roll, Audio & Video

Once a script is approved, the production phase transforms textual scenes into synchronized audio, avatar presenter clips, dynamic b-roll visuals, and translated multi-language exports.

* **Audio Synthesis & TTS**: Scene text lines are processed through text-to-speech engines, applying vocal emotions, speeds, and custom voice clones.
* **Presenter Avatars & Video Rendering**: Visual pipelines handle avatar capture, frame generation, and scene compositing to create talking-head or video-only podcast outputs.
* **B-Roll & Chart Composition**: Scenes featuring numeric metrics automatically generate visual chart representations and background video clips.
* **Dubbing & Translation**: The dubbing engine (`_execute_dubbing_task`) provides high-quality speech translation and voice-cloned localization across target languages [backend/api/podcast/handlers/dubbing.py:73-86]().

For complete implementation details on render workers, media storage paths, and queue management, see [Podcast Rendering: Avatars, B-Roll, Audio & Video](#6.2.2).

Sources:
- `backend/api/podcast/handlers/dubbing.py:73-86`

---

## Backend Architecture & API Registry

The Podcast Maker exposes a modular set of FastAPI routers under the `/api/podcast` prefix [backend/api/podcast/router.py:18-32](). Each sub-domain is handled by dedicated micro-services and handler files.

```mermaid
graph TD
    MainRouter["router.py (/api/podcast)"] --> Projects["projects.py"]
    MainRouter --> Analysis["analysis.py"]
    MainRouter --> Research["research.py (Exa)"]
    MainRouter --> Script["script.py (Scenes)"]
    MainRouter --> Audio["audio.py & avatar.py"]
    MainRouter --> Dubbing["dubbing.py"]
    MainRouter --> Video["video.py & broll.py"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 2: Backend router hierarchy mapping FastAPI endpoints in `backend/api/podcast/router.py`.*

Sources:
- `backend/api/podcast/router.py:15-32`

---

# Page: Podcast Workflow: Create, Analyze, Research & Script

# Podcast Workflow: Create, Analyze, Research & Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/images.py](backend/api/images.py)
- [backend/api/podcast/handlers/analysis.py](backend/api/podcast/handlers/analysis.py)
- [backend/api/podcast/handlers/projects.py](backend/api/podcast/handlers/projects.py)
- [backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md](backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md)
- [backend/services/blog_writer/seo/blog_content_seo_analyzer.py](backend/services/blog_writer/seo/blog_content_seo_analyzer.py)
- [backend/services/intelligence/agent_context_vfs.py](backend/services/intelligence/agent_context_vfs.py)
- [backend/services/intelligence/agent_flat_context.py](backend/services/intelligence/agent_flat_context.py)
- [backend/services/persona/enhanced_linguistic_analyzer.py](backend/services/persona/enhanced_linguistic_analyzer.py)
- [backend/services/podcast_service.py](backend/services/podcast_service.py)
- [backend/services/research/trends/google_trends_service.py](backend/services/research/trends/google_trends_service.py)
- [backend/services/subscription/limit_validation.py](backend/services/subscription/limit_validation.py)
- [backend/services/subscription/schema_utils.py](backend/services/subscription/schema_utils.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/test_agent_context_vfs.py](backend/tests/test_agent_context_vfs.py)
- [backend/tests/test_enterprise_gsc_services.py](backend/tests/test_enterprise_gsc_services.py)
- [backend/tests/test_seo_dashboard_routes_smoke.py](backend/tests/test_seo_dashboard_routes_smoke.py)
- [backend/tests/test_sif2_issue_fixes.py](backend/tests/test_sif2_issue_fixes.py)
- [frontend/src/components/PodcastMaker/AnalysisPanel/AnalysisTabNav.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/AnalysisTabNav.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/AudienceTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/AudienceTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/CTATab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/CTATab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/GuestTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/GuestTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/HookTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/HookTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/OutlineTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/OutlineTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/ResearchTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/ResearchTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/TakeawaysTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/TakeawaysTab.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/TitlesTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/TitlesTab.tsx)
- [frontend/src/components/PodcastMaker/CreateModal.tsx](frontend/src/components/PodcastMaker/CreateModal.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/AvatarSelector.tsx](frontend/src/components/PodcastMaker/CreateStep/AvatarSelector.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/CreateActions.tsx](frontend/src/components/PodcastMaker/CreateStep/CreateActions.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/CreateHeader.tsx](frontend/src/components/PodcastMaker/CreateStep/CreateHeader.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/PodcastConfiguration.tsx](frontend/src/components/PodcastMaker/CreateStep/PodcastConfiguration.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/TopicUrlInput.tsx](frontend/src/components/PodcastMaker/CreateStep/TopicUrlInput.tsx)
- [frontend/src/components/PodcastMaker/CreateStep/TrendingTopicsModal.tsx](frontend/src/components/PodcastMaker/CreateStep/TrendingTopicsModal.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/QuerySelection.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/QuerySelection.tsx)
- [frontend/src/components/PodcastMaker/ui/GlassyCard.tsx](frontend/src/components/PodcastMaker/ui/GlassyCard.tsx)

</details>



## Purpose and Scope
This document details the technical implementation of the ALwrity Podcast creation workflow (Section 6.2.1). It covers project initiation via `CreateModal`, configuration parameters, website and category research intake, AI idea enhancement, pre-cost estimation, query selection, analysis tabs, and script generation. 

Sources: `frontend/src/components/PodcastMaker/CreateModal.tsx:1-84`, `backend/api/podcast/handlers/analysis.py:1-45`

---

## 1. Project Initiation & `CreateModal` Architecture
The podcast creation flow starts in the React frontend with `CreateModal.tsx`, which orchestrates user input across multiple configuration steps: topic/URL input (`TopicUrlInput.tsx`), presenter avatar selection (`AvatarSelector.tsx`), and workflow execution actions (`CreateActions.tsx`).

When a user submits a project, a POST request is dispatched to backend project handlers (`backend/api/podcast/handlers/projects.py`) to initialize the database record with metadata such as duration, speaker count, and budget caps.

```mermaid
graph TD
    subgraph "Frontend UI Layer"
        A["CreateModal"] --> B["TopicUrlInput"]
        A --> C["AvatarSelector"]
        A --> D["CreateActions"]
    end
    subgraph "Backend API Layer"
        D -->|"POST /api/podcast/projects"| E["create_project()"]
        E --> F["PodcastService"]
    end
    subgraph "Data Layer"
        F --> G["SQLite PodcastProject Table"]
    end

    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 1: Project Initiation Flow from Frontend UI to Backend Persistence.*

Sources: `frontend/src/components/PodcastMaker/CreateModal.tsx:1-151`, `frontend/src/components/PodcastMaker/CreateStep/TopicUrlInput.tsx:1-67`, `frontend/src/components/PodcastMaker/CreateStep/AvatarSelector.tsx:1-60`, `backend/api/podcast/handlers/projects.py:25-75`

---

## 2. Cost Pre-Estimation & AI Idea Enhancement
Before running expensive research and generation pipelines, ALwrity calculates a cost projection via the `pre_estimate_cost` endpoint (`backend/api/podcast/handlers/analysis.py`). This endpoint evaluates duration, speaker count, query count, and modality constraints against pricing models.

```mermaid
graph TD
    subgraph "Natural Language & UI"
        H["UserConfigInput"] -->|"duration, speakers, mode"| I["pre_estimate_cost()"]
    end
    subgraph "Code Entity Space"
        I -->|"backend/api/podcast/handlers/analysis.py"| J["estimate_podcast_cost()"]
        J -->|"Query DB Pricing"| K["APIProviderPricing Table"]
        I -->|"enhance_podcast_idea()"| L["PodcastBibleService"]
        L -->|"serialize_bible()"| M["llm_text_gen"]
    end

    style H fill:#f9f9f9,stroke:#333,stroke-width:2px
    style J fill:#f9f9f9,stroke:#333,stroke-width:2px
    style M fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 2: Cost Estimation and Topic Enhancement Pipeline.*

### Key Backend Functions
* `pre_estimate_cost`: Defined in `backend/api/podcast/handlers/analysis.py:48-114`, takes `PodcastPreEstimateRequest` and computes expected token and media generation expenses.
* `enhance_podcast_idea`: Defined in `backend/api/podcast/handlers/analysis.py:116-169`, leverages the user's `PodcastBible` configuration for hyper-personalization during topic expansion.

Sources: `backend/api/podcast/handlers/analysis.py:48-169`

---

## 3. Research & Query Selection
Once an idea is enhanced, the system generates research queries and content angles. Users interact with `QuerySelection.tsx` to refine search terms, select target snippets, and incorporate scraped web insights or category research.

| Component / Function | File Path | Role |
| :--- | :--- | :--- |
| `QuerySelection` | `frontend/src/components/PodcastMaker/PodcastDashboard/QuerySelection.tsx` | Allows users to pick or edit research queries for automated Exa/SIF fetching. |
| `TopicUrlInput` | `frontend/src/components/PodcastMaker/CreateStep/TopicUrlInput.tsx` | Handles manual text entry, speech-to-text transcription, and URL metadata scraping. |
| `AvatarSelector` | `frontend/src/components/PodcastMaker/CreateStep/AvatarSelector.tsx` | Manages asset browser selection, brand avatars, and selfie capture. |

Sources: `frontend/src/components/PodcastMaker/PodcastDashboard/QuerySelection.tsx:1-20`, `frontend/src/components/PodcastMaker/CreateStep/TopicUrlInput.tsx:1-67`, `frontend/src/components/PodcastMaker/CreateStep/AvatarSelector.tsx:1-60`

---

## 4. Analysis Tabs & Script Generation Structure
Generated research and outline components are displayed through specialized UI tabs. The analysis output structure feeds directly into the script generation and Podcast Bible context stores.

```typescript
// Conceptual schema representing analysis payload segments
interface PodcastAnalysisResponse {
  audience: { demographics: string[]; pain_points: string[] };
  keywords: string[];
  titles: string[];
  outline: Array<{ segment_title: string; duration_minutes: number; talking_points: string[] }>;
  research_queries: string[];
}
```

Sources: `frontend/src/components/PodcastMaker/AnalysisPanel/AnalysisTabNav.tsx:1-20`, `backend/api/podcast/handlers/analysis.py:26-37`

---

# Page: Podcast Rendering: Avatars, B-Roll, Audio & Video

# Podcast Rendering: Avatars, B-Roll, Audio & Video

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/CHANGELOG.md](backend/CHANGELOG.md)
- [backend/api/podcast/constants.py](backend/api/podcast/constants.py)
- [backend/api/podcast/handlers/audio.py](backend/api/podcast/handlers/audio.py)
- [backend/api/podcast/handlers/avatar.py](backend/api/podcast/handlers/avatar.py)
- [backend/api/podcast/handlers/broll.py](backend/api/podcast/handlers/broll.py)
- [backend/api/podcast/handlers/dubbing.py](backend/api/podcast/handlers/dubbing.py)
- [backend/api/podcast/handlers/images.py](backend/api/podcast/handlers/images.py)
- [backend/api/podcast/handlers/video.py](backend/api/podcast/handlers/video.py)
- [backend/api/podcast/router.py](backend/api/podcast/router.py)
- [backend/api/podcast/utils.py](backend/api/podcast/utils.py)
- [backend/api/story_writer/routes/scene_animation.py](backend/api/story_writer/routes/scene_animation.py)
- [backend/api/story_writer/task_manager.py](backend/api/story_writer/task_manager.py)
- [backend/api/story_writer/utils/auth.py](backend/api/story_writer/utils/auth.py)
- [backend/api/subscription/routes/logs.py](backend/api/subscription/routes/logs.py)
- [backend/api/video_studio/handlers/avatar.py](backend/api/video_studio/handlers/avatar.py)
- [backend/api/video_studio/task_manager.py](backend/api/video_studio/task_manager.py)
- [backend/docs/AUTO_DUBBING.md](backend/docs/AUTO_DUBBING.md)
- [backend/migrate_schema.py](backend/migrate_schema.py)
- [backend/scripts/migrate_video_studio_uploads_to_workspace.py](backend/scripts/migrate_video_studio_uploads_to_workspace.py)
- [backend/services/__init__.py](backend/services/__init__.py)
- [backend/services/dubbing/__init__.py](backend/services/dubbing/__init__.py)
- [backend/services/llm_providers/main_image_editing.py](backend/services/llm_providers/main_image_editing.py)
- [backend/services/podcast/broll_composer.py](backend/services/podcast/broll_composer.py)
- [backend/services/podcast/broll_service.py](backend/services/podcast/broll_service.py)
- [backend/services/podcast/video_combination_service.py](backend/services/podcast/video_combination_service.py)
- [backend/services/scheduler/__init__.py](backend/services/scheduler/__init__.py)
- [backend/services/translation/__init__.py](backend/services/translation/__init__.py)
- [backend/services/translation/base_translation.py](backend/services/translation/base_translation.py)
- [backend/services/translation/deepl_translator.py](backend/services/translation/deepl_translator.py)
- [backend/services/wavespeed/generators/video/generation.py](backend/services/wavespeed/generators/video/generation.py)
- [backend/utils/error_normalization.py](backend/utils/error_normalization.py)
- [backend/utils/media_utils.py](backend/utils/media_utils.py)
- [backend/utils/storage_paths.py](backend/utils/storage_paths.py)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/index.ts](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/index.ts)
- [frontend/src/components/PodcastMaker/CameraSelfie.tsx](frontend/src/components/PodcastMaker/CameraSelfie.tsx)
- [frontend/src/components/PodcastMaker/RenderQueue.tsx](frontend/src/components/PodcastMaker/RenderQueue.tsx)
- [frontend/src/components/PodcastMaker/RenderQueue/SceneActionButtons.tsx](frontend/src/components/PodcastMaker/RenderQueue/SceneActionButtons.tsx)
- [frontend/src/components/PodcastMaker/RenderQueue/SceneCard.tsx](frontend/src/components/PodcastMaker/RenderQueue/SceneCard.tsx)
- [frontend/src/components/PodcastMaker/RenderQueue/useRenderQueue.ts](frontend/src/components/PodcastMaker/RenderQueue/useRenderQueue.ts)
- [frontend/src/components/PodcastMaker/RobustCamera.tsx](frontend/src/components/PodcastMaker/RobustCamera.tsx)
- [frontend/src/components/PodcastMaker/ScriptEditor/SceneEditor.tsx](frontend/src/components/PodcastMaker/ScriptEditor/SceneEditor.tsx)
- [frontend/src/components/PodcastMaker/ScriptEditor/ScriptEditor.tsx](frontend/src/components/PodcastMaker/ScriptEditor/ScriptEditor.tsx)
- [frontend/src/components/PodcastMaker/ScriptEditor/ScriptEditorContext.tsx](frontend/src/components/PodcastMaker/ScriptEditor/ScriptEditorContext.tsx)
- [frontend/src/components/PodcastMaker/ScriptEditor/parts/BrollInfoPanel.tsx](frontend/src/components/PodcastMaker/ScriptEditor/parts/BrollInfoPanel.tsx)
- [frontend/src/utils/devLogger.ts](frontend/src/utils/devLogger.ts)
- [frontend/src/utils/mediaCache.ts](frontend/src/utils/mediaCache.ts)

</details>



This page covers the technical implementation of the Podcast Maker rendering pipeline in ALwrity. It details how approved scripts and presenter assets are transformed into rich multimedia outputs, including presenter avatar capture and AI generation, audio voice synthesis and stitching, programmatic B-roll chart animation, video generation via WaveSpeed InfiniteTalk, and multi-language audio dubbing.

---

## 1. Avatar Capture, Upload & Presenter Generation

The avatar subsystem manages presenter visual identity across podcast projects. Users can upload custom photos or capture selfies directly via the browser camera interface, which are then stored in tenant-isolated directories and transformed into professional podcast presenters using image editing models.

Client-side camera access is handled by the `RobustCamera` component (`frontend/src/components/PodcastMaker/RobustCamera.tsx:28-220`), which manages `MediaStream` lifecycles, permissions handling (`NotAllowedError`, `NotFoundError`, etc.), and canvas-based frame capture. 

Once an image file is captured or selected, it is submitted via `POST /api/podcast/avatar/upload` (`backend/api/podcast/handlers/avatar.py:50-135`). This handler validates that the file is an image (`image/*`), enforces a 5MB size limit, and saves the asset into the tenant-specific workspace directory resolved via `_get_podcast_avatars_dir()` (`backend/api/podcast/handlers/avatar.py:43-47`).

```mermaid
graph TD
    Client["RobustCamera.tsx"] -->|upload image file| UploadRoute["upload_podcast_avatar in backend/api/podcast/handlers/avatar.py"]
    UploadRoute -->|enforce size & type| Validation["Image Validation (5MB max)"]
    Validation -->|save file| MediaDir["_get_podcast_avatars_dir in backend/api/podcast/constants.py"]
    MediaDir -->|persist record| AssetLib["save_asset_to_library in utils/asset_tracker.py"]
    Client -->|request transformation| MakeRoute["make_avatar_presentable in backend/api/podcast/handlers/avatar.py"]
    MakeRoute -->|load bytes| LoadUtil["load_podcast_image_bytes in backend/api/podcast/utils.py"]
    LoadUtil -->|edit image| ImageEdit["edit_image in services/llm_providers/main_image_editing.py"]
```

**Sources:**
- `backend/api/podcast/handlers/avatar.py:1-165`
- `frontend/src/components/PodcastMaker/RobustCamera.tsx:28-220`
- `backend/api/podcast/constants.py:25-54`

---

## 2. Audio Handling, Voice Cloning & Combination

Podcast audio generation relies on `StoryAudioGenerationService` instantiated through `get_podcast_audio_service()` (`backend/api/podcast/constants.py:65-68`). Voice samples and synthesized audio files are managed through tenant-scoped endpoints in `backend/api/podcast/handlers/audio.py`.

Audio file loading utilizes helper functions like `load_podcast_audio_bytes()` (`backend/api/podcast/utils.py:47-75`), which restricts resolution to `/api/podcast/audio/` paths to prevent path traversal vulnerabilities. To optimize performance during multi-scene rendering, voice samples are cached in an in-memory LRU cache (`_voice_sample_cache`) with a 30-minute TTL (`backend/api/podcast/handlers/audio.py:46-68`). 

The frontend `ScriptEditor` component coordinates audio combination across scenes by extracting valid audio URLs (filtering out temporary blob URLs) and invoking the backend combination endpoint (`frontend/src/components/PodcastMaker/ScriptEditor/ScriptEditor.tsx:160-188`).

```mermaid
graph TD
    ScriptUI["ScriptEditor.tsx"] -->|collect audio URLs| CombineRoute["combineAudio in backend/api/podcast/handlers/audio.py"]
    CombineRoute -->|fetch bytes| LoadAudio["load_podcast_audio_bytes in backend/api/podcast/utils.py"]
    LoadAudio -->|check tenant workspace| MediaRead["get_podcast_media_read_dirs in backend/api/podcast/constants.py"]
    CombineRoute -->|stitch & save| AudioService["StoryAudioGenerationService in services/story_writer/audio_generation_service.py"]
```

**Sources:**
- `backend/api/podcast/handlers/audio.py:40-173`
- `backend/api/podcast/utils.py:47-75`
- `backend/api/podcast/constants.py:57-68`
- `frontend/src/components/PodcastMaker/ScriptEditor/ScriptEditor.tsx:160-188`

---

## 3. B-Roll Composition & Chart Animation Engine

Programmatic B-roll and visual overlays are orchestrated by `BrollService` (`backend/services/podcast/broll_service.py:33-52`). This service bridges research insights and structured data into rendered MP4 video files.

Chart previews are generated during the writing phase via `generate_chart_preview()` (`backend/services/podcast/broll_service.py:70-96`), which delegates rendering to the shared `ChartService`. Individual scene B-rolls are constructed via `generate_scene_broll()` (`backend/services/podcast/broll_service.py:98-154`), combining an `Insight` dataclass (containing key insights, supporting statistics, and visual cue types such as `bar_comparison`, `line_trend`, or `pie`) with `SceneAssets` (background images and optional avatar videos).

Background rendering tasks for B-roll scenes are managed asynchronously through `_execute_broll_scene_task()` (`backend/api/podcast/handlers/broll.py:64-126`), updating progress states via the shared `task_manager`.

```mermaid
graph TD
    ClientReq["ChartPreviewRequest in backend/api/podcast/handlers/broll.py"] -->|POST /preview/chart| PreviewRoute["generate_chart_preview in services/podcast/broll_service.py"]
    PreviewRoute -->|render chart| ChartSvc["ChartService in services/chart_service.py"]
    SceneReq["BrollSceneRequest in backend/api/podcast/handlers/broll.py"] -->|background task| BrollTask["_execute_broll_scene_task in backend/api/podcast/handlers/broll.py"]
    BrollTask -->|instantiate insight| InsightObj["Insight & SceneAssets in services/podcast/broll_composer.py"]
    InsightObj -->|dispatch scene| Dispatch["dispatch_scene in services/podcast/broll_composer.py"]
    Dispatch -->|compose video| Compose["compose_video in services/podcast/broll_composer.py"]
```

**Sources:**
- `backend/services/podcast/broll_service.py:33-191`
- `backend/api/podcast/handlers/broll.py:64-198`

---

## 4. Video Generation & Scene Animation Pipeline

Video generation renders talking-head avatars and animated scene backdrops by integrating WaveSpeed AI's `InfiniteTalk` service. 

Scene animation execution is offloaded to background threads using a `ThreadPoolExecutor` (`_video_executor` with max workers set to 2 in `backend/api/podcast/handlers/video.py:40-42`). The background task `_execute_podcast_video_task()` (`backend/api/video/handlers/video.py:96-164`) resolves project context (such as the Podcast Bible and analysis metadata), packages scene narrations and image prompts, and passes image and audio byte streams to `animate_scene_with_voiceover()` (`backend/api/video/handlers/video.py:159`).

Error normalization is handled by `_extract_error_message()` (`backend/api/video/handlers/video.py:45-93`), which parses upstream WaveSpeed API errors, inspects JSON response payloads for credit shortages, and preserves subscription modal flags for the frontend.

```mermaid
graph TD
    ClientVideo["Video Generation Request"] -->|POST /video/generate| VideoRoute["backend/api/podcast/handlers/video.py"]
    VideoRoute -->|submit to thread pool| ThreadPool["_video_executor ThreadPoolExecutor"]
    ThreadPool -->|run task| TaskFunc["_execute_podcast_video_task in backend/api/podcast/handlers/video.py"]
    TaskFunc -->|load project context| DBService["PodcastService in services/podcast_service.py"]
    TaskFunc -->|call animation service| InfiniteTalk["animate_scene_with_voiceover in services/wavespeed/infinitetalk"]
    InfiniteTalk -->|track usage & credits| UsageTracker["track_video_usage in services/llm_providers/main_video_generation.py"]
```

**Sources:**
- `backend/api/podcast/handlers/video.py:7-164`

---

## 5. Dubbing & Translation Pipelines

The dubbing subsystem translates podcast audio into target languages while optionally preserving the speaker's original voice using AI voice cloning. 

Dubbing operations are coordinated by `AudioDubbingService` within asynchronous background workers (`_execute_dubbing_task` and `_execute_voice_clone_task` in `backend/api/podcast/handlers/dubbing.py:73-183`). These tasks support progress callbacks linked directly to `task_manager` to report percentage completion and step messages to clients.

Resolved dubbed audio assets are stored in tenant-isolated subdirectories under podcast audio media (`_get_dubbed_audio_dir` in `backend/api/podcast/handlers/dubbing.py:42-48`), with traversal-safe file resolution implemented in `_resolve_dubbed_audio_file()` (`backend/api/podcast/handlers/dubbing.py:51-70`).

```mermaid
graph TD
    DubClient["Dubbing Request"] -->|POST /audio/dub| DubRoute["backend/api/podcast/handlers/dubbing.py"]
    DubRoute -->|dispatch background task| DubTask["_execute_dubbing_task in backend/api/podcast/handlers/dubbing.py"]
    DubTask -->|resolve output dir| DubDir["_get_dubbed_audio_dir in backend/api/podcast/handlers/dubbing.py"]
    DubTask -->|invoke service| DubService["AudioDubbingService in services/dubbing/"]
    DubService -->|translate & clone| DubEngine["Dubbing & Voice Clone Engine"]
```

**Sources:**
- `backend/api/podcast/handlers/dubbing.py:8-183`

---

# Page: LinkedIn Studio

# LinkedIn Studio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/routers/linkedin.py](backend/routers/linkedin.py)
- [backend/services/integrations/linkedin/unipile_client.py](backend/services/integrations/linkedin/unipile_client.py)
- [backend/services/linkedin_service.py](backend/services/linkedin_service.py)
- [frontend/src/components/LinkedInWriter/LinkedInWriter.tsx](frontend/src/components/LinkedInWriter/LinkedInWriter.tsx)
- [frontend/src/components/LinkedInWriter/components/Header.tsx](frontend/src/components/LinkedInWriter/components/Header.tsx)
- [frontend/src/components/LinkedInWriter/components/LinkedInConnectedProfileCard.tsx](frontend/src/components/LinkedInWriter/components/LinkedInConnectedProfileCard.tsx)
- [frontend/src/components/LinkedInWriter/components/LinkedInConnectionPlaceholder.tsx](frontend/src/components/LinkedInWriter/components/LinkedInConnectionPlaceholder.tsx)
- [frontend/src/components/LinkedInWriter/components/WelcomeMessage.tsx](frontend/src/components/LinkedInWriter/components/WelcomeMessage.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/DashboardRadialWorkflow.tsx](frontend/src/components/LinkedInWriter/components/dashboard/DashboardRadialWorkflow.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/LinkedInDashboardHero.tsx](frontend/src/components/LinkedInWriter/components/dashboard/LinkedInDashboardHero.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/LinkedInStudioTour.tsx](frontend/src/components/LinkedInWriter/components/dashboard/LinkedInStudioTour.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/OptimiseProfileControl.tsx](frontend/src/components/LinkedInWriter/components/dashboard/OptimiseProfileControl.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/ProfileAnalysisReadyModal.tsx](frontend/src/components/LinkedInWriter/components/dashboard/ProfileAnalysisReadyModal.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/WorkflowActionModals.tsx](frontend/src/components/LinkedInWriter/components/dashboard/WorkflowActionModals.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/dashboardRadialLayout.ts](frontend/src/components/LinkedInWriter/components/dashboard/dashboardRadialLayout.ts)
- [frontend/src/components/LinkedInWriter/components/dashboard/dashboardWorkflowConfig.ts](frontend/src/components/LinkedInWriter/components/dashboard/dashboardWorkflowConfig.ts)
- [frontend/src/components/LinkedInWriter/components/index.ts](frontend/src/components/LinkedInWriter/components/index.ts)
- [frontend/src/components/LinkedInWriter/styles/alwrity-copilot.css](frontend/src/components/LinkedInWriter/styles/alwrity-copilot.css)
- [frontend/src/components/TextEditor/TextSelectionHandler.tsx](frontend/src/components/TextEditor/TextSelectionHandler.tsx)
- [frontend/src/services/linkedInWriterApi.ts](frontend/src/services/linkedInWriterApi.ts)
- [frontend/src/utils/walkthroughs/linkedInStudioTourSteps.ts](frontend/src/utils/walkthroughs/linkedInStudioTourSteps.ts)

</details>



## Purpose & Scope

LinkedIn Studio is ALwrity’s integrated digital-marketing operating subsystem designed for professional branding, content generation, profile optimization, audience growth, and direct publishing on LinkedIn. It combines an AI-driven Copilot writing environment, a radial lifecycle dashboard, social platform integrations via Unipile, and comprehensive post analytics.

This parent page provides a high-level overview of the LinkedIn Studio architecture and links out to its specialized child pages:
- [LinkedIn Content Generation & Editor](#6.3.1)
- [LinkedIn Profile Optimization & Growth Engine](#6.3.2)
- [LinkedIn Publishing & Post Analytics](#6.3.3)

---

## 1. Studio Architecture & Component Hierarchy

The LinkedIn Studio frontend is anchored by the `LinkedInWriter` root component, which provisions the platform persona context and delegates UI rendering across tabs like the editor, growth engine, and analytics.

```mermaid
graph TD
    A["LinkedInWriter"] --> B["PlatformPersonaProvider"]
    B --> C["LinkedInWriterContent"]
    C --> D["Header & Navigation"]
    C --> E["WelcomeMessage / DashboardHero"]
    C --> F["ContentEditor"]
    C --> G["GrowthEnginePanel"]
    C --> H["PostAnalyticsPanel"]
    
    sub:sources["Sources: frontend/src/components/LinkedInWriter/LinkedInWriter.tsx"]
```
*Sources: [frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:54-60]()*

---

## 2. Content Generation & Editor Overview

The content creation workflow supports multiple format generators (posts, articles, carousels, and video scripts) backed by the FastAPI backend (`[backend/routers/linkedin.py:141-159]()`). Grounding mechanisms incorporate real-time web search sources, citations, and quality metrics directly into the editor view.

For comprehensive details on prompt generators, Copilot actions, persistence management, and grounding displays, see [LinkedIn Content Generation & Editor](#6.3.1).

*Sources: [frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:114-119](), [backend/routers/linkedin.py:141-159]()*

---

## 3. Profile Optimization & Growth Engine Overview

The LinkedIn Growth Engine features a radial dashboard layout (`[frontend/src/components/LinkedInWriter/components/dashboard/LinkedInDashboardHero.tsx:12-16]()`) that visualizes the content lifecycle—from planning and creation to publishing, analytics, engagement, and remarketing (`[frontend/src/components/LinkedInWriter/components/dashboard/DashboardRadialWorkflow.tsx:123-126]`). It includes profile connection cards and strength validators.

For details on the 7-phase profile pipeline, validation rubrics, topic recommendations, and optimization backlogs, see [LinkedIn Profile Optimization & Growth Engine](#6.3.2).

*Sources: [frontend/src/components/LinkedInWriter/components/dashboard/LinkedInDashboardHero.tsx:12-16](), [frontend/src/components/LinkedInWriter/components/dashboard/DashboardRadialWorkflow.tsx:123-126]()*

---

## 4. Publishing & Post Analytics Overview

Publishing and social account interactions are managed via the Unipile client (`[backend/services/integrations/linkedin/unipile_client.py:196-218]()`), which handles hosted authentication links, account lists, profile identifiers, and message delivery.

For details on publish routes, panel UI, posts service, and analytics tab bars, see [LinkedIn Publishing & Post Analytics](#6.3.3).

*Sources: [backend/services/integrations/linkedin/unipile_client.py:196-218]()*

---

## 5. System Entity Mapping

The following diagram bridges the natural language concepts of LinkedIn Studio to their underlying codebase entities and service files.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Studio Shell & Routing"]
        B["Content Generation APIs"]
        C["Growth & Dashboard Workflow"]
        D["Social Integration & Publishing"]
    end

    subgraph "Code Entity Space"
        A --> E["LinkedInWriter.tsx"]
        B --> F["routers/linkedin.py"]
        C --> G["LinkedInDashboardHero.tsx"]
        D --> H["unipile_client.py"]
    end

    sub:sources["Sources: frontend/src/components/LinkedInWriter/LinkedInWriter.tsx, backend/routers/linkedin.py, frontend/src/components/LinkedInWriter/components/dashboard/LinkedInDashboardHero.tsx, backend/services/integrations/linkedin/unipile_client.py"]
```
*Sources: [frontend/src/components/LinkedInWriter/LinkedInWriter.tsx](), [backend/routers/linkedin.py](), [frontend/src/components/LinkedInWriter/components/dashboard/LinkedInDashboardHero.tsx](), [backend/services/integrations/linkedin/unipile_client.py]()*

---

# Page: LinkedIn Content Generation & Editor

# LinkedIn Content Generation & Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/models/linkedin_models.py](backend/models/linkedin_models.py)
- [backend/routers/linkedin.py](backend/routers/linkedin.py)
- [backend/services/integrations/linkedin/unipile_client.py](backend/services/integrations/linkedin/unipile_client.py)
- [backend/services/linkedin/content_generator.py](backend/services/linkedin/content_generator.py)
- [backend/services/linkedin/content_generator_prompts/article_prompts.py](backend/services/linkedin/content_generator_prompts/article_prompts.py)
- [backend/services/linkedin/content_generator_prompts/carousel_generator.py](backend/services/linkedin/content_generator_prompts/carousel_generator.py)
- [backend/services/linkedin/content_generator_prompts/carousel_prompts.py](backend/services/linkedin/content_generator_prompts/carousel_prompts.py)
- [backend/services/linkedin/content_generator_prompts/post_prompts.py](backend/services/linkedin/content_generator_prompts/post_prompts.py)
- [backend/services/linkedin/content_generator_prompts/video_script_generator.py](backend/services/linkedin/content_generator_prompts/video_script_generator.py)
- [backend/services/linkedin/content_generator_prompts/video_script_prompts.py](backend/services/linkedin/content_generator_prompts/video_script_prompts.py)
- [backend/services/linkedin_service.py](backend/services/linkedin_service.py)
- [frontend/src/components/LinkedInWriter/LinkedInWriter.tsx](frontend/src/components/LinkedInWriter/LinkedInWriter.tsx)
- [frontend/src/components/LinkedInWriter/components/ContentEditor.tsx](frontend/src/components/LinkedInWriter/components/ContentEditor.tsx)
- [frontend/src/components/LinkedInWriter/components/GroundingDataDisplay.tsx](frontend/src/components/LinkedInWriter/components/GroundingDataDisplay.tsx)
- [frontend/src/components/LinkedInWriter/components/Header.tsx](frontend/src/components/LinkedInWriter/components/Header.tsx)
- [frontend/src/components/LinkedInWriter/components/LinkedInConnectedProfileCard.tsx](frontend/src/components/LinkedInWriter/components/LinkedInConnectedProfileCard.tsx)
- [frontend/src/components/LinkedInWriter/components/LoadingIndicator.tsx](frontend/src/components/LinkedInWriter/components/LoadingIndicator.tsx)
- [frontend/src/components/LinkedInWriter/components/ProgressTracker.tsx](frontend/src/components/LinkedInWriter/components/ProgressTracker.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/OptimiseProfileControl.tsx](frontend/src/components/LinkedInWriter/components/dashboard/OptimiseProfileControl.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/ProfileAnalysisReadyModal.tsx](frontend/src/components/LinkedInWriter/components/dashboard/ProfileAnalysisReadyModal.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/WorkflowActionModals.tsx](frontend/src/components/LinkedInWriter/components/dashboard/WorkflowActionModals.tsx)
- [frontend/src/components/LinkedInWriter/components/index.ts](frontend/src/components/LinkedInWriter/components/index.ts)
- [frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts](frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts)
- [frontend/src/components/LinkedInWriter/utils/contentFormatters.ts](frontend/src/components/LinkedInWriter/utils/contentFormatters.ts)
- [frontend/src/components/LinkedInWriter/utils/enhancedPersistence.ts](frontend/src/components/LinkedInWriter/utils/enhancedPersistence.ts)
- [frontend/src/components/TextEditor/CitationHoverHandler.tsx](frontend/src/components/TextEditor/CitationHoverHandler.tsx)
- [frontend/src/components/TextEditor/ContentDisplayArea.tsx](frontend/src/components/TextEditor/ContentDisplayArea.tsx)
- [frontend/src/components/TextEditor/TextSelectionHandler.tsx](frontend/src/components/TextEditor/TextSelectionHandler.tsx)
- [frontend/src/services/linkedInWriterApi.ts](frontend/src/services/linkedInWriterApi.ts)

</details>



## Purpose and Scope

Section 6.3.1 covers the technical implementation of the **LinkedIn Content Generation & Editor** surface within ALwrity. This module provides professional content generation across four formats—posts, articles, carousels, and video scripts—integrated with real-time web research grounding, inline writing assistance, Copilot actions, and session persistence.

Sources: [`frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:1-60](), [`backend/services/linkedin/content_generator.py:1-35]()

---

## 1. Frontend Component Hierarchy & State Management

The LinkedIn Studio frontend is anchored by `LinkedInWriter` which wraps the view inside a `PlatformPersonaProvider` configured for the `linkedin` platform [frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:54-60](). The core business logic is encapsulated within the `useLinkedInWriter` custom hook, managing state variables for drafts, generation status, progress steps, and direct API actions.

```mermaid
title "Frontend Component & Hook Architecture"
graph TD
    subcode["Code Entity Space"]
    LW["LinkedInWriter.tsx"] --> LWC["LinkedInWriterContent.tsx"]
    LWC --> ULW["useLinkedInWriter.ts"]
    LWC --> CE["ContentEditor.tsx"]
    CE --> CDA["ContentDisplayArea.tsx"]
    CE --> WAC["WritingAssistantCard.tsx"]
    ULW --> LIAPI["linkedInWriterApi.ts"]
    
    style LW fill:#fff,stroke:#000,stroke-width:1px
    style LWC fill:#fff,stroke:#000,stroke-width:1px
    style ULW fill:#fff,stroke:#000,stroke-width:1px
    style CE fill:#fff,stroke:#000,stroke-width:1px
    style CDA fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [`frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:50-120](), [`frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts:18-35]()

### Key State & Hook Entities

| Entity Name | File Path | Role & Responsibilities |
| :--- | :--- | :--- |
| `LinkedInWriter` | `frontend/src/components/LinkedInWriter/LinkedInWriter.tsx` | Entry component initializing persona context and rendering view layout. |
| `useLinkedInWriter` | `frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts` | Manages draft text, progress steps, generation triggers, and history state. |
| `ContentEditor` | `frontend/src/components/LinkedInWriter/components/ContentEditor.tsx` | Manages editing modes, text selection replacement, and tool integration. |
| `ContentDisplayArea` | `frontend/src/components/TextEditor/ContentDisplayArea.tsx` | Renders formatted markdown, highlights citations, and anchors writing assistant cards. |

Sources: [`frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:50-60](), [`frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts:18-35](), [`frontend/src/components/LinkedInWriter/components/ContentEditor.tsx:38-57]()

---

## 2. Backend Generation Pipeline & API Architecture

When a generation request is initiated, the FastAPI router validates the user context and rate limits before delegating execution to `LinkedInService` [backend/routers/linkedin.py:141-187](). The generation flow combines research retrieval via `ResearchHandler` with LLM text synthesis via `ContentGenerator` [backend/services/linkedin_service.py:71-126]().

```mermaid
title "Backend Generation & Research Pipeline"
graph TD
    subcode["Code Entity Space"]
    API["router (/api/linkedin/generate-post)"] --> LS["LinkedInService.generate_linkedin_post"]
    LS --> RH["ResearchHandler.conduct_research"]
    LS --> CG["ContentGenerator.generate_grounded_post_content"]
    CG --> LLM["llm_text_gen"]
    LS --> CP["ContentGenerator.generate_post"]
    
    style API fill:#fff,stroke:#000,stroke-width:1px
    style LS fill:#fff,stroke:#000,stroke-width:1px
    style RH fill:#fff,stroke:#000,stroke-width:1px
    style CG fill:#fff,stroke:#000,stroke-width:1px
    style LLM fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [`backend/routers/linkedin.py:141-187](), [`backend/services/linkedin_service.py:71-126]()

### Core Backend Services

| Class / Function | File Path | Description |
| :--- | :--- | :--- |
| `generate_post` | `backend/routers/linkedin.py` | FastAPI route handling post generation with Clerk auth and rate limits. |
| `LinkedInService` | `backend/services/linkedin_service.py` | Central facade coordinating research, grounding, and quality analysis. |
| `ContentGenerator` | `backend/services/linkedin/content_generator.py` | Manages platform persona caching, prompt construction, and citation extraction. |
| `llm_text_gen` | `backend/services/llm_providers/main_text_generation.py` | Provider-agnostic text generation utility supporting multi-LLM backends. |

Sources: [`backend/routers/linkedin.py:160-187](), [`backend/services/linkedin_service.py:36-48](), [`backend/services/linkedin/content_generator.py:33-48]()

---

## 3. Prompt Generators & Content Formats

The system supports four dedicated content structures through specialized prompt builders and generators located in `backend/services/linkedin/content_generator_prompts/`:

1. **Posts (`PostPromptBuilder`)**: Generates short-form updates with hook optimization, hashtag categorization, and call-to-action integration.
2. **Articles (`ArticlePromptBuilder`)**: Generates long-form thought-leadership pieces with section outlines and SEO metadata.
3. **Carousels (`CarouselGenerator`)**: Produces slide-by-slide breakdowns with visual element instructions and design notes.
4. **Video Scripts (`VideoScriptGenerator`)**: Outputs structured scripts containing visual hooks, primary dialogue segments, captions, and thumbnail suggestions.

Sources: [`backend/services/linkedin/content_generator.py:19-27](), [`frontend/src/services/linkedInWriterApi.ts:55-107]()

---

## 4. Grounding Display & Citation Integration

Grounded content generation injects real-time research findings (Exa/Tavily/Google) into the LLM context. The resulting text includes `[Source N]` markers. The frontend parses these markers to render interactive citation hover cards (`CitationHoverHandler`) and grounding metadata panels (`GroundingDataDisplay`).

```mermaid
title "Grounding & Citation Data Flow"
graph TD
    subcode["Code Entity Space"]
    RS["ResearchSources (Exa/Tavily)"] --> CG["ContentGenerator._build_research_context"]
    CG --> LLM["llm_text_gen"]
    LLM --> RES["LinkedInPostResponse (with citations)"]
    RES --> FDC["formatDraftContent()"]
    FDC --> CDA["ContentDisplayArea.tsx"]
    CDA --> CHH["CitationHoverHandler.tsx"]
    
    style RS fill:#fff,stroke:#000,stroke-width:1px
    style CG fill:#fff,stroke:#000,stroke-width:1px
    style LLM fill:#fff,stroke:#000,stroke-width:1px
    style RES fill:#fff,stroke:#000,stroke-width:1px
    style CDA fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [`backend/services/linkedin/content_generator.py:111-138](), [`frontend/src/components/TextEditor/ContentDisplayArea.tsx:78-82]()

---

## 5. Persistence & Asset Management

The editor maintains robust state persistence via `CopilotPersistenceManager` and local storage utilities, saving chat histories, user preferences, and draft contents across sessions. Additionally, users can persist generated drafts directly into the platform's central Asset Library using `saveLinkedInToAssetLibrary`.

Sources: [`frontend/src/components/LinkedInWriter/LinkedInWriter.tsx:27-30](), [`frontend/src/components/LinkedInWriter/hooks/useLinkedInWriter.ts:1-16]()

---

# Page: LinkedIn Profile Optimization & Growth Engine

# LinkedIn Profile Optimization & Growth Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/linkedin_social_routes.py](backend/api/linkedin_social_routes.py)
- [backend/models/linkedin_social_models.py](backend/models/linkedin_social_models.py)
- [backend/prompts/linkedin/profile_optimization_prompt.py](backend/prompts/linkedin/profile_optimization_prompt.py)
- [backend/services/integrations/linkedin/profile_optimization_rubric.py](backend/services/integrations/linkedin/profile_optimization_rubric.py)
- [backend/services/integrations/linkedin/profile_optimization_service.py](backend/services/integrations/linkedin/profile_optimization_service.py)
- [backend/services/integrations/linkedin/profile_optimization_types.py](backend/services/integrations/linkedin/profile_optimization_types.py)
- [backend/services/integrations/linkedin/profile_optimization_validator.py](backend/services/integrations/linkedin/profile_optimization_validator.py)
- [backend/services/integrations/linkedin/profile_repository.py](backend/services/integrations/linkedin/profile_repository.py)
- [backend/services/integrations/linkedin/profile_validation_service.py](backend/services/integrations/linkedin/profile_validation_service.py)
- [backend/services/integrations/linkedin/profile_validation_types.py](backend/services/integrations/linkedin/profile_validation_types.py)
- [backend/services/integrations/linkedin/topic_recommendation_service.py](backend/services/integrations/linkedin/topic_recommendation_service.py)
- [backend/services/integrations/linkedin_oauth.py](backend/services/integrations/linkedin_oauth.py)
- [backend/tests/api/test_linkedin_profile_route.py](backend/tests/api/test_linkedin_profile_route.py)
- [backend/tests/services/integrations/linkedin/test_profile_optimization_llm.py](backend/tests/services/integrations/linkedin/test_profile_optimization_llm.py)
- [backend/tests/services/integrations/linkedin/test_profile_optimization_rubric.py](backend/tests/services/integrations/linkedin/test_profile_optimization_rubric.py)
- [backend/tests/services/integrations/linkedin/test_profile_optimization_service.py](backend/tests/services/integrations/linkedin/test_profile_optimization_service.py)
- [backend/tests/services/integrations/linkedin/test_profile_optimization_validator.py](backend/tests/services/integrations/linkedin/test_profile_optimization_validator.py)
- [frontend/src/api/linkedinSocial.ts](frontend/src/api/linkedinSocial.ts)
- [frontend/src/components/LinkedInWriter/components/ProfileCompletion/LinkedInProfileSetupPanel.tsx](frontend/src/components/LinkedInWriter/components/ProfileCompletion/LinkedInProfileSetupPanel.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/LinkedInAdvisorActionsBar.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/LinkedInAdvisorActionsBar.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/LinkedInProfileDebugStrip.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/LinkedInProfileDebugStrip.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationCard.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationCard.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationIntro.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationIntro.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationPanel.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationPanel.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationSummaryBar.tsx](frontend/src/components/LinkedInWriter/components/ProfileOptimization/ProfileOptimizationSummaryBar.tsx)
- [frontend/src/components/LinkedInWriter/components/ProfileOptimization/profileOptimizationLabels.ts](frontend/src/components/LinkedInWriter/components/ProfileOptimization/profileOptimizationLabels.ts)
- [frontend/src/components/LinkedInWriter/components/TopicRecommendations/TopicRecommendationsPanel.tsx](frontend/src/components/LinkedInWriter/components/TopicRecommendations/TopicRecommendationsPanel.tsx)
- [frontend/src/components/LinkedInWriter/components/TopicRecommendations/TopicRecommendationsSummaryBar.tsx](frontend/src/components/LinkedInWriter/components/TopicRecommendations/TopicRecommendationsSummaryBar.tsx)
- [frontend/src/components/LinkedInWriter/components/dashboard/DashboardActionModal.tsx](frontend/src/components/LinkedInWriter/components/dashboard/DashboardActionModal.tsx)
- [frontend/src/hooks/useLinkedInProfileCompletion.ts](frontend/src/hooks/useLinkedInProfileCompletion.ts)
- [frontend/src/hooks/useLinkedInProfileOptimization.ts](frontend/src/hooks/useLinkedInProfileOptimization.ts)
- [frontend/src/hooks/useLinkedInSocialConnection.ts](frontend/src/hooks/useLinkedInSocialConnection.ts)

</details>



## Purpose & Scope
This document specifies the technical architecture, data flow, and implementation details of the LinkedIn Profile Optimization & Growth Engine within the ALwrity platform. The engine operates as a 7-phase analytical pipeline that ingests raw LinkedIn profile data via external providers (such as Unipile or Zernio), builds a normalized semantic profile context, executes a deterministic scoring rubric, derives AI profile intelligence via Gemini LLM integration, and manages an interactive profile optimization backlog with batched completion tracking.

Sources: `backend/api/linkedin_social_routes.py:134-142` [backend/api/linkedin_social_routes.py](), `backend/models/linkedin_social_models.py:90-213` [backend/models/linkedin_social_models.py]()

---

## 1. The 7-Phase Profile Intelligence Pipeline
The profile optimization engine processes user accounts through seven sequential analytical phases, tracked in both backend services and frontend UI hooks.

```mermaid
graph TD
    sub5["Natural Language Space: User Profile Pipeline"]
    sub6["Code Entity Space: Backend Services & Routes"]

    Phase1["Phase 1: Acquire Profile Data"] --> Route1["backend/api/linkedin_social_routes.py:get_linkedin_profile"]
    Route1 --> Service1["services/integrations/linkedin/profile_service.py:get_or_fetch_profile"]

    Phase2["Phase 2: Build Profile Context"] --> Service2["services/integrations/linkedin/profile_context_service.py:get_or_build_profile_context"]
    
    Phase3["Phase 3: Validate Profile"] --> Service3["services/integrations/linkedin/profile_validation_service.py:get_or_validate_profile_context"]

    Phase4["Phase 4: Profile Completion"] --> Service4["services/integrations/linkedin/profile_completion_service.py:complete_profile"]

    Phase5["Phase 5: AI Profile Intelligence"] --> Service5["services/integrations/linkedin/profile_intelligence_service.py:get_or_generate_profile_intelligence"]

    Phase6["Phase 6: Topic Recommendations"] --> Service6["services/integrations/linkedin/topic_recommendation_service.py:get_or_generate_topic_recommendations"]

    Phase7["Phase 7: Profile Optimization"] --> Service7["services/integrations/linkedin/profile_optimization_service.py:get_or_generate_profile_optimization"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px,color:#000;
```
*Figure 1: Bridge from Natural Language Pipeline Phases to Backend Code Entities.*

Sources: `backend/api/linkedin_social_routes.py:134-142` [backend/api/linkedin_social_routes.py](), `frontend/src/hooks/useLinkedInProfileCompletion.ts:101-181` [frontend/src/hooks/useLinkedInProfileCompletion.ts]()

---

## 2. Validation Rubric & Scoring
The validation layer evaluates profile completeness and computes best-practice optimization scores (0–100) using a deterministic rule engine before invoking LLM generation.

| Rule ID / Section | Target Field / Criterion | Severity | Impact on Score |
|-------------------|--------------------------|----------|-----------------|
| `headline` | Professional title & keyword density | High | Deducts 15 pts |
| `summary` | About section narrative length > 150 chars | High | Deducts 20 pts |
| `profile_photo` | Presence of avatar image URL | High | Deducts 15 pts |
| `custom_url` | Clean public identifier slug | Medium | Deducts 10 pts |
| `experience` | At least 1 detailed work history entry | High | Deducts 20 pts |
| `skills` | Minimum 5 endorsed skills | Medium | Deducts 10 pts |

The score basis transitions dynamically (`rubric` → `rubric_with_progress` → `completeness_fallback`) as the user completes optimization tasks in the frontend UI.

Sources: `backend/models/linkedin_social_models.py:105-121` [backend/models/linkedin_social_models.py](), `backend/services/integrations/linkedin/profile_optimization_rubric.py:59-62` [backend/services/integrations/linkedin/profile_optimization_rubric.py]()

---

## 3. Topic Recommendations & Growth Impact
Phase 6 analyzes the synthesized profile intelligence and produces actionable topic recommendations. Each recommendation specifies its target audience, growth impact (`High`, `Medium`, `Low`), and recommended format (`LinkedIn Post` or `LinkedIn Article`).

```json
{
  "id": "rec-1",
  "title": "Scaling FastAPI Microservices under High Load",
  "why_this_fits": "Aligns with your senior backend engineering expertise and target audience of platform engineers.",
  "recommended_format": "LinkedIn Post",
  "target_audience": ["Software Engineers", "Backend Leads"],
  "growth_impact": "High"
}
```

Frontend state management for these recommendations is handled via `useLinkedInProfileCompletion` and rendered using `TopicRecommendationsPanel`.

Sources: `frontend/src/api/linkedinSocial.ts:161-181` [frontend/src/api/linkedinSocial.ts](), `frontend/src/hooks/useLinkedInProfileCompletion.ts:115-124` [frontend/src/hooks/useLinkedInProfileCompletion.ts]()

---

## 4. Profile Optimization Backlog & Batching
Phase 7 generates an optimization backlog containing 10–15 recommendations stored in the per-user SQLite database (`backend/services/integrations/linkedin_oauth.py`). The active batch presents 5 items at a time (`PROFILE_OPTIMIZATION_ACTIVE_BATCH_SIZE`).

```mermaid
graph TD
    sub5["Natural Language Space: Optimization Backlog Flow"]
    sub6["Code Entity Space: State & Storage Modules"]

    UserClick["User Clicks Improve My Profile"] --> Hook["useLinkedInProfileOptimization.ts:loadOptimization"]
    Hook --> API["linkedinSocial.ts:runLinkedInProfileOptimization"]
    API --> Route["linkedin_social_routes.py:get_or_generate_profile_optimization"]
    Route --> Storage["profile_repository.py:save_profile_optimization"]
    Storage --> DB[("sqlite3: linkedin_oauth_tokens / analysis_context")]
    
    ItemComplete["User Completes Recommendation"] --> CompleteHook["useLinkedInProfileOptimization.ts:markOptimizationItemComplete"]
    CompleteHook --> CompleteRoute["linkedin_social_routes.py:complete_profile_optimization_recommendation"]
    CompleteRoute --> Service["profile_optimization_service.py:advance_profile_optimization_batch"]
    Service --> NextBatch["Load Next Batch / Dispatch Strength Update"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px,color:#000;
```
*Figure 2: Bridge from Backlog Actions to Storage and State Management Entities.*

Sources: `backend/services/integrations/linkedin/profile_optimization_types.py:13-17` [backend/services/integrations/linkedin/profile_optimization_types.py](), `frontend/src/hooks/useLinkedInProfileOptimization.ts:64-150` [frontend/src/hooks/useLinkedInProfileOptimization.ts](), `backend/services/integrations/linkedin_oauth.py:148-164` [backend/services/integrations/linkedin_oauth.py]()

---

## 5. LLM Validators, Prompts & Error Handling
The optimization service uses Gemini models (`gemini-2.5-flash`) governed by strict Pydantic models and JSON schemas to prevent malformed LLM responses.

* **Schema Definition**: `profile_optimization_json_schema()` and `profile_optimization_gemini_json_schema()` define strict property validations for recommendations.
* **Validator**: `validate_profile_optimization_batch_payload()` enforces array bounds and required properties (`profile_section`, `issue`, `why_it_matters`, `current_state_summary`, `recommended_action`, `impact`, `effort`).
* **Error Handling**: Structured failures are caught and formatted using `_make_analysis_error` in `backend/api/linkedin_social_routes.py`, returning standardized `ProfileAnalysisErrorResponse` objects with phase numbers, error codes, and user-facing messages.

Sources: `backend/services/integrations/linkedin/profile_optimization_types.py:84-104` [backend/services/integrations/linkedin/profile_optimization_types.py](), `backend/api/linkedin_social_routes.py:147-173` [backend/api/linkedin_social_routes.py](), `backend/services/integrations/linkedin/profile_optimization_validator.py:24-26` [backend/services/integrations/linkedin/profile_optimization_validator.py]()

---

# Page: LinkedIn Publishing & Post Analytics

# LinkedIn Publishing & Post Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/linkedin_posts_routes.py](backend/api/linkedin_posts_routes.py)
- [backend/models/linkedin_posts_models.py](backend/models/linkedin_posts_models.py)
- [backend/services/integrations/linkedin/posts_service.py](backend/services/integrations/linkedin/posts_service.py)
- [backend/services/integrations/linkedin/unipile_provider.py](backend/services/integrations/linkedin/unipile_provider.py)
- [backend/tests/api/test_linkedin_publish_route.py](backend/tests/api/test_linkedin_publish_route.py)
- [backend/tests/test_linkedin_unipile_publish.py](backend/tests/test_linkedin_unipile_publish.py)
- [docs/linkedin/LinkedIn_Style.md](docs/linkedin/LinkedIn_Style.md)
- [docs/linkedin_post_analytics_phase1_roadmap.md](docs/linkedin_post_analytics_phase1_roadmap.md)
- [frontend/src/components/LinkedInWriter/components/LinkedInWriterTabBar.tsx](frontend/src/components/LinkedInWriter/components/LinkedInWriterTabBar.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/EmptyState.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/EmptyState.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/EngagementSummary.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/EngagementSummary.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/ErrorState.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/ErrorState.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/LoadingState.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/LoadingState.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/PostAnalyticsPanel.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/PostAnalyticsPanel.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/PostCard.tsx](frontend/src/components/LinkedInWriter/components/PostAnalytics/PostCard.tsx)
- [frontend/src/components/LinkedInWriter/components/PostAnalytics/index.ts](frontend/src/components/LinkedInWriter/components/PostAnalytics/index.ts)
- [frontend/src/components/LinkedInWriter/components/PublishLinkedInPanel.tsx](frontend/src/components/LinkedInWriter/components/PublishLinkedInPanel.tsx)
- [frontend/src/components/LinkedInWriter/hooks/usePostAnalytics.ts](frontend/src/components/LinkedInWriter/hooks/usePostAnalytics.ts)

</details>



### Purpose and Scope
This page documents the technical implementation of LinkedIn publishing, Unipile provider integration, post analytics backend services, and frontend management components within ALwrity's LinkedIn Studio (`6.3.3`). It covers the end-to-end architecture from UI tabs and hooks down to backend normalization models and Unipile API interactions.

---

### 1. Unipile Integration & Provider Architecture

ALwrity integrates with LinkedIn via the Unipile API. The `UnipileProvider` class handles account connections, while `PostsService` manages fetching, parsing, and normalizing user posts and engagement metrics.

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace ["Natural Language & Domain Concepts"]
    A["LinkedIn Account Connection"]
    B["Post & Metric Retrieval"]
    C["Data Normalization"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    D["UnipileProvider"]:::class
    E["PostsService"]:::class
    F["_normalize_post & _normalize_engagement"]:::func
    G["PostEngagementMetrics & LinkedInPost"]:::model
  end

  A --> D
  B --> E
  C --> F
  F --> G

  classDef class fill:#f9f9f9,stroke:#333,stroke-width:2px;
  classDef func fill:#f9f9f9,stroke:#333,stroke-width:2px;
  classDef model fill:#f9f9f9,stroke:#333,stroke-width:2px;
```

`UnipileProvider` is initialized with API keys and DSN configuration [backend/services/integrations/linkedin/unipile_provider.py:136-153](). It provides methods to resolve user display names and avatars while filtering out internal platform IDs [backend/services/integrations/linkedin/unipile_provider.py:60-120]().

Sources:
- `backend/services/integrations/linkedin/unipile_provider.py:60-153`
- `backend/services/integrations/linkedin/posts_service.py:151-184`

---

### 2. Publishing Workflow & Routes

Publishing operations are controlled from the React frontend via `PublishLinkedInPanel`, which verifies social connection status before executing publish requests.

```mermaid
flowchart LR
  subgraph Frontend ["Frontend UI Space"]
    A["PublishLinkedInPanel.tsx"]
    B["useLinkedInSocialConnection"]
  end

  subgraph Backend ["Backend API Space"]
    C["publishLinkedInPost"]
    D["run_publish_preflight"]
    E["UnipileProvider"]
  end

  A -->|checks connection| B
  A -->|invokes API| C
  C -->|executes| D
  D -->|pushes via| E
```

The `PublishLinkedInPanel` component checks whether an account is connected (`connected`), validates that the target is a personal profile rather than an organization (`!isOrgTarget`), and ensures the draft text is non-empty before enabling the publication button [frontend/src/components/LinkedInWriter/components/PublishLinkedInPanel.tsx:21-38](). Upon clicking, it invokes `publishLinkedInPost` and surfaces success or error states [frontend/src/components/LinkedInWriter/components/PublishLinkedInPanel.tsx:43-62]().

Sources:
- `frontend/src/components/LinkedInWriter/components/PublishLinkedInPanel.tsx:21-134`

---

### 3. Post Analytics Backend & Data Models

The `PostsService` handles interactions with Unipile's posts endpoints, mapping raw JSON responses into strongly-typed Pydantic schemas defined in `models/linkedin_posts_models.py`.

```python
# Conceptual flow of normalization in PostsService
raw_response = await self._client.get_user_posts(...)
posts = [_normalize_post(item) for item in raw_response.get("items", [])]
```

Key models include:
- `PostEngagementMetrics`: Tracks reactions, comments, reposts, impressions, clicks, followers gained, and calculated `engagement_rate` [backend/models/linkedin_posts_models.py:15-33]().
- `LinkedInPost`: Represents a single post with author metadata, share URL, timestamp, and reaction states [backend/models/linkedin_posts_models.py:53-88]().
- `PostListResponse`: Supports cursor-based pagination with `has_more` and `total_count` flags [backend/models/linkedin_posts_models.py:90-108]().

The service normalizes engagement counters with robust fallbacks between top-level properties and nested analytics objects [backend/services/integrations/linkedin/posts_service.py:78-107]().

Sources:
- `backend/services/integrations/linkedin/posts_service.py:27-141`
- `backend/models/linkedin_posts_models.py:15-108`

---

### 4. Frontend Analytics Panel, Hooks & Tab Bar

The frontend LinkedIn Studio interface is organized through a tab bar component (`LinkedInWriterTabBar`) that controls view switching between the dashboard, growth engine, recommendations, and analytics [frontend/src/components/LinkedInWriter/components/LinkedInWriterTabBar.tsx:10-54]().

```mermaid
flowchart TD
  subgraph UI ["User Interface Space"]
    A["LinkedInWriterTabBar.tsx"]
    B["PostAnalyticsPanel.tsx"]
    C["PostCard.tsx"]
    D["EngagementSummary.tsx"]
  end

  subgraph StateManagement ["State & API Hooks"]
    E["usePostAnalytics.ts"]
    F["postAnalyticsApi client"]
  end

  A -->|switches tab to analytics| B
  B -->|calls hook| E
  E -->|fetches data via| F
  B -->|renders metrics| D
  B -->|renders list| C
```

The `usePostAnalytics` hook manages component state (`idle`, `loading`, `loaded`, `error`), session storage caching with a 30-minute TTL, and pagination via `loadMorePosts` [frontend/src/components/LinkedInWriter/hooks/usePostAnalytics.ts:8-158]().

`PostAnalyticsPanel` renders summary cards (`EngagementSummary`), post counts, and individual post items (`PostCard`) which support text truncation toggling and "Generate Similar Post" actions [frontend/src/components/LinkedInWriter/components/PostAnalytics/PostAnalyticsPanel.tsx:16-170]().

Sources:
- `frontend/src/components/LinkedInWriter/components/LinkedInWriterTabBar.tsx:1-54`
- `frontend/src/components/LinkedInWriter/hooks/usePostAnalytics.ts:1-158`
- `frontend/src/components/LinkedInWriter/components/PostAnalytics/PostAnalyticsPanel.tsx:1-170`
- `frontend/src/components/LinkedInWriter/components/PostAnalytics/PostCard.tsx:1-215`
- `frontend/src/components/LinkedInWriter/components/PostAnalytics/EngagementSummary.tsx:1-204`

---

# Page: Story Writer, YouTube Studio, Facebook Writer & Campaign/Product Marketing

# Story Writer, YouTube Studio, Facebook Writer & Campaign/Product Marketing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-forced-user-id.yml](.github/workflows/lint-forced-user-id.yml)
- [backend/alwrity_utils/environment_setup.py](backend/alwrity_utils/environment_setup.py)
- [backend/api/facebook_writer/services/post_service.py](backend/api/facebook_writer/services/post_service.py)
- [backend/api/facebook_writer/services/remaining_services.py](backend/api/facebook_writer/services/remaining_services.py)
- [backend/api/facebook_writer/services/story_service.py](backend/api/facebook_writer/services/story_service.py)
- [backend/api/story_writer/routes/video_generation.py](backend/api/story_writer/routes/video_generation.py)
- [backend/api/story_writer/utils/media_utils.py](backend/api/story_writer/utils/media_utils.py)
- [backend/api/subscription/__init__.py](backend/api/subscription/__init__.py)
- [backend/api/subscription/routes/payment.py](backend/api/subscription/routes/payment.py)
- [backend/api/youtube/handlers/audio.py](backend/api/youtube/handlers/audio.py)
- [backend/api/youtube/handlers/avatar.py](backend/api/youtube/handlers/avatar.py)
- [backend/api/youtube/handlers/images.py](backend/api/youtube/handlers/images.py)
- [backend/api/youtube/paths.py](backend/api/youtube/paths.py)
- [backend/api/youtube/router.py](backend/api/youtube/router.py)
- [backend/middleware/logging_middleware.py](backend/middleware/logging_middleware.py)
- [backend/scripts/check_forced_user_id_patterns.py](backend/scripts/check_forced_user_id_patterns.py)
- [backend/services/monitoring_data_service.py](backend/services/monitoring_data_service.py)
- [backend/services/product_marketing/product_image_service.py](backend/services/product_marketing/product_image_service.py)
- [backend/services/story_writer/audio_generation_service.py](backend/services/story_writer/audio_generation_service.py)
- [backend/services/story_writer/image_generation_service.py](backend/services/story_writer/image_generation_service.py)
- [backend/services/story_writer/video_generation_service.py](backend/services/story_writer/video_generation_service.py)
- [backend/services/strategy_copilot_service.py](backend/services/strategy_copilot_service.py)
- [backend/services/user_workspace_manager.py](backend/services/user_workspace_manager.py)
- [backend/services/workspace_dirs.py](backend/services/workspace_dirs.py)
- [backend/services/workspace_paths.py](backend/services/workspace_paths.py)
- [backend/sif_release_readiness_checks.py](backend/sif_release_readiness_checks.py)
- [backend/tests/test_no_import_time_mkdir.py](backend/tests/test_no_import_time_mkdir.py)
- [backend/tests/test_user_workspace_manager.py](backend/tests/test_user_workspace_manager.py)
- [frontend/src/components/BlogWriter/BlogWriterUtils/PhaseContent.tsx](frontend/src/components/BlogWriter/BlogWriterUtils/PhaseContent.tsx)
- [frontend/src/components/BlogWriter/BlogWriterUtils/usePhaseRestoration.ts](frontend/src/components/BlogWriter/BlogWriterUtils/usePhaseRestoration.ts)
- [frontend/src/components/BlogWriter/BlogWriterUtils/useSEOManager.ts](frontend/src/components/BlogWriter/BlogWriterUtils/useSEOManager.ts)
- [frontend/src/data/toolCategories.ts](frontend/src/data/toolCategories.ts)
- [frontend/src/hooks/useCampaignCreator.ts](frontend/src/hooks/useCampaignCreator.ts)
- [frontend/src/hooks/useCollections.ts](frontend/src/hooks/useCollections.ts)
- [frontend/src/hooks/useContentAssets.ts](frontend/src/hooks/useContentAssets.ts)
- [frontend/src/hooks/usePhaseNavigation.ts](frontend/src/hooks/usePhaseNavigation.ts)
- [frontend/src/hooks/useProductMarketing.ts](frontend/src/hooks/useProductMarketing.ts)
- [frontend/src/hooks/useRealTimeData.ts](frontend/src/hooks/useRealTimeData.ts)
- [frontend/src/services/hallucinationDetectorService.ts](frontend/src/services/hallucinationDetectorService.ts)
- [frontend/src/services/seoApiService.ts](frontend/src/services/seoApiService.ts)
- [frontend/src/services/writingAssistantService.ts](frontend/src/services/writingAssistantService.ts)

</details>



## Purpose and Scope
This page details the implementation and data flow for ALwrity's secondary and specialized content surfaces: Story Writer media services, YouTube Studio OAuth and media handlers, Facebook Writer specialized content services, and the Campaign Creator/Product Marketing frontend hooks and backend services.

---

## 1. Story Writer Media Services
The Story Writer module converts textual narratives into multi-media outputs including synchronized audio narrations, generated imagery, and structured videos. 

Backend operations are divided across specialized media generation services located in `backend/services/story_writer/` and orchestrated through FastAPI routers such as `backend/api/story_writer/routes/video_generation.py`. Media utility functions (`backend/api/story_writer/utils/media_utils.py`) handle asset packaging and temporary file cleanups.

```mermaid
title "Story Writer Natural Language to Code Entity Space"
graph TD
    subgraph "Natural Language Space"
        A["User Story Prompt"] --> B["Video Generation Request"]
        C["Audio Narration Script"] --> D["Speech Synthesis"]
    end
    subgraph "Code Entity Space"
        B --> E["video_generation_router() api/story_writer/routes/video_generation.py"]
        E --> F["VideoGenerationService backend/services/story_writer/video_generation_service.py"]
        D --> G["AudioGenerationService backend/services/story_writer/audio_generation_service.py"]
        F --> H["ImageGenerationService backend/services/story_writer/image_generation_service.py"]
        H --> I["MediaUtils backend/api/story_writer/utils/media_utils.py"]
    end
```
*Sources: `backend/api/story_writer/routes/video_generation.py`, `backend/services/story_writer/video_generation_service.py`, `backend/services/story_writer/audio_generation_service.py`, `backend/services/story_writer/image_generation_service.py`, `backend/api/story_writer/utils/media_utils.py`*

---

## 2. YouTube Studio OAuth & Handlers
YouTube Studio integrates authentication flows, avatar generation, audio track mixing, and visual asset generation. The main router is registered at `backend/api/youtube/router.py`, utilizing specific modular handlers and path definitions (`backend/api/youtube/paths.py`).

```mermaid
title "YouTube Studio Architecture and Handlers"
graph TD
    subgraph "YouTube Studio Surface"
        J["OAuth Flow & Token Monitor"] --> K["YouTubeRouter backend/api/youtube/router.py"]
        L["Asset Requests"] --> K
    end
    subgraph "Handler Entities"
        K --> M["AvatarHandler backend/api/youtube/handlers/avatar.py"]
        K --> N["AudioHandler backend/api/youtube/handlers/audio.py"]
        K --> O["ImageHandler backend/api/youtube/handlers/images.py"]
        K --> P["YouTubePaths backend/api/youtube/paths.py"]
    end
```
*Sources: `backend/api/youtube/router.py`, `backend/api/youtube/handlers/avatar.py`, `backend/api/youtube/handlers/audio.py`, `backend/api/youtube/handlers/images.py`, `backend/api/youtube/paths.py`*

---

## 3. Facebook Writer Services
The Facebook Writer suite provides specialized generation for posts, stories, reels, carousels, events, and hashtags. 

- **Story Generation**: `FacebookStoryService` (`[backend/api/facebook_writer/services/story_service.py:14-17]()`) constructs prompts incorporating persona context, applies vertical 9:16 image generation parameters, and returns visual layout suggestions (`[backend/api/facebook_writer/services/story_service.py:32-88]()`).
- **Reels, Carousels, Events & Hashtags**: Implemented in `[backend/api/facebook_writer/services/remaining_services.py:9-154]()`, providing scene breakdowns for reels, multi-slide structures for carousels, event description templates, and category-driven hashtag extraction.
- **Post Service**: Manages standard text and link posts via `backend/api/facebook_writer/services/post_service.py`.

*Sources: `backend/api/facebook_writer/services/story_service.py`, `backend/api/facebook_writer/services/remaining_services.py`, `backend/api/facebook_writer/services/post_service.py`*

---

## 4. Campaign Creator & Product Marketing Hooks
Campaign orchestration and product marketing features utilize dedicated frontend custom hooks and specialized backend image/copy processors.

- **Campaign Creator Hook**: `useCampaignCreator` (`[frontend/src/hooks/useCampaignCreator.ts:154-232]()`) manages campaign blueprints (`CampaignBlueprint`), asset proposals (`AssetProposal`), channel packs (`ChannelPack`), and asset preflight audits (`AssetAuditResult`).
- **Product Marketing Hook**: `useProductMarketing` manages product-specific contexts and asset generation state.
- **Product Image Service**: `backend/services/product_marketing/product_image_service.py` handles background removal, relighting, and product-focused image enhancement.

*Sources: `frontend/src/hooks/useCampaignCreator.ts`, `frontend/src/hooks/useProductMarketing.ts`, `backend/services/product_marketing/product_image_service.py`*

---

# Page: Planning, SEO & Growth

# Planning, SEO & Growth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/seo_dashboard.py](backend/api/seo_dashboard.py)
- [backend/models/semantic_health_check.py](backend/models/semantic_health_check.py)
- [backend/models/semantic_monitoring_snapshot.py](backend/models/semantic_monitoring_snapshot.py)
- [backend/services/intelligence/monitoring/semantic_dashboard.py](backend/services/intelligence/monitoring/semantic_dashboard.py)
- [backend/services/onboarding/progress_service.py](backend/services/onboarding/progress_service.py)
- [backend/services/scheduler/core/check_cycle_handler.py](backend/services/scheduler/core/check_cycle_handler.py)
- [backend/services/seo/dashboard_service.py](backend/services/seo/dashboard_service.py)
- [backend/tests/test_sif4_p0_foundation.py](backend/tests/test_sif4_p0_foundation.py)
- [frontend/src/api/seoDashboard.ts](frontend/src/api/seoDashboard.ts)
- [frontend/src/components/MainDashboard/MainDashboard.tsx](frontend/src/components/MainDashboard/MainDashboard.tsx)

</details>



This parent page provides a high-level overview of ALwrity's planning, search engine optimization (SEO), growth engines, and command center dashboards. These modules combine content strategy formulation, real-time semantic monitoring, multi-platform analytics (Google Search Console and Bing), automated backlink outreach, and the main user dashboard.

For deep technical details, refer to the child pages:
- [Content Planning & Strategy Engine](#7.1)
- [SEO Dashboard & SEO Tools](#7.2)
- [Backlink Outreach](#7.3)
- [Main Dashboard & Team Activity](#7.4)

```mermaid
graph TD
    A["Planning & SEO OS"] --> B["Content Strategy Engine"]
    A --> C["SEO Dashboard API"]
    A --> D["Backlink Outreach"]
    A --> E["Main Dashboard Shell"]
    
    B -->|Persists via| F["OnboardingDataIntegrationService"]
    C -->|Orchestrates via| G["SEODashboardService"]
    C -->|Monitors via| H["RealTimeSemanticMonitor"]
    E -->|Renders via| I["MainDashboard.tsx"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `backend/api/seo_dashboard.py:1-38` [backend/api/seo_dashboard.py:1-38](), `backend/services/seo/dashboard_service.py:38-51` [backend/services/seo/dashboard_service.py:38-51](), `frontend/src/components/MainDashboard/MainDashboard.tsx:1-30` [frontend/src/components/MainDashboard/MainDashboard.tsx:1-30]()*

---

## Content Planning & Strategy Engine

The Content Planning and Strategy Engine orchestrates long-term editorial calendars, AI-powered strategy generation, and brand alignment using onboarding data integration. It translates raw user intent and website analysis into actionable, structured content strategies.

For comprehensive details on strategy CRUD endpoints, autofill mechanics, calendar generation, and intelligence panels, see [Content Planning & Strategy Engine](#7.1).

*Sources: `backend/api/seo_dashboard.py:15-24` [backend/api/seo_dashboard.py:15-24]()*

---

## SEO Dashboard & SEO Tools

The SEO Dashboard aggregates analytics from Google Search Console (GSC) [backend/services/gsc_service.py:1-10]() and Bing Webmaster Tools [backend/services/integrations/bing_oauth.py:1-10]() via `SEODashboardService` [backend/services/seo/dashboard_service.py:38-51](). It pairs traditional ranking metrics with the Semantic Intelligence Framework (SIF) through `RealTimeSemanticMonitor` [backend/services/intelligence/monitoring/semantic_dashboard.py:64-114]() to track semantic health, technical audits, and content gaps.

```mermaid
graph TD
    subgraph "Frontend Client"
        A["seoDashboard.ts"] -->|GET /api/seo-dashboard/data| B["seo_dashboard.py"]
    end
    subgraph "Backend Services"
        B -->|Invokes| C["SEODashboardService"]
        C -->|Fetches GSC| D["GSCService"]
        C -->|Fetches Bing| E["BingOAuthService"]
        B -->|Queries SIF| F["RealTimeSemanticMonitor"]
        F -->|Persists Ledger| G["SemanticHealthCheck"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: `backend/api/seo_dashboard.py:1-40` [backend/api/seo_dashboard.py:1-40](), `backend/services/seo/dashboard_service.py:38-51` [backend/services/seo/dashboard_service.py:38-51](), `frontend/src/api/seoDashboard.ts:127-215` [frontend/src/api/seoDashboard.ts:127-215]()*

For endpoints, semantic health scoring, GSC/Bing sync routines, and sitemap/pagespeed tooling, see [SEO Dashboard & SEO Tools](#7.2).

*Sources: `backend/api/seo_dashboard.py:112-200` [backend/api/seo_dashboard.py:112-200]()*

---

## Backlink Outreach

The Backlink Outreach module manages end-to-end link building campaigns. It handles prospect discovery, lead management, validation policies, automated SMTP email dispatch, and IMAP reply monitoring.

For architectural specifics on campaign workflows, outreach stores, and inbox synchronization, see [Backlink Outreach](#7.3).

*Sources: `backend/api/seo_dashboard.py:1-20` [backend/api/seo_dashboard.py:1-20]()*

---

## Main Dashboard & Team Activity

The Main Dashboard serves as the central command hub (`MainDashboard.tsx`) [frontend/src/components/MainDashboard/MainDashboard.tsx:43-45](). It binds lifecycle pillars, the Today workflow widget, team huddle feeds, SIF indexing health polling [frontend/src/components/MainDashboard/MainDashboard.tsx:132-165](), and asynchronous onboarding background tasks status [frontend/src/components/MainDashboard/MainDashboard.tsx:168-192]().

For layout definitions, state management via Zustand stores, and approvals interfaces, see [Main Dashboard & Team Activity](#7.4).

*Sources: `frontend/src/components/MainDashboard/MainDashboard.tsx:36-192` [frontend/src/components/MainDashboard/MainDashboard.tsx:36-192]()*

---

# Page: Content Planning & Strategy Engine

# Content Planning & Strategy Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/content_planning/api/content_strategy/__init__.py](backend/api/content_planning/api/content_strategy/__init__.py)
- [backend/api/content_planning/api/content_strategy/endpoints/__init__.py](backend/api/content_planning/api/content_strategy/endpoints/__init__.py)
- [backend/api/content_planning/api/content_strategy/endpoints/ai_generation_endpoints.py](backend/api/content_planning/api/content_strategy/endpoints/ai_generation_endpoints.py)
- [backend/api/content_planning/api/content_strategy/endpoints/analytics_endpoints.py](backend/api/content_planning/api/content_strategy/endpoints/analytics_endpoints.py)
- [backend/api/content_planning/api/content_strategy/endpoints/strategy_crud.py](backend/api/content_planning/api/content_strategy/endpoints/strategy_crud.py)
- [backend/api/content_planning/api/content_strategy/endpoints/streaming_endpoints.py](backend/api/content_planning/api/content_strategy/endpoints/streaming_endpoints.py)
- [backend/api/content_planning/api/router.py](backend/api/content_planning/api/router.py)
- [backend/api/content_planning/api/routes/strategies.py](backend/api/content_planning/api/routes/strategies.py)
- [backend/api/content_planning/monitoring_routes.py](backend/api/content_planning/monitoring_routes.py)
- [backend/api/content_planning/services/content_strategy/ai_analysis/__init__.py](backend/api/content_planning/services/content_strategy/ai_analysis/__init__.py)
- [backend/api/content_planning/services/content_strategy/ai_analysis/ai_recommendations.py](backend/api/content_planning/services/content_strategy/ai_analysis/ai_recommendations.py)
- [backend/api/content_planning/services/content_strategy/ai_analysis/prompt_engineering.py](backend/api/content_planning/services/content_strategy/ai_analysis/prompt_engineering.py)
- [backend/api/content_planning/services/content_strategy/ai_analysis/quality_validation.py](backend/api/content_planning/services/content_strategy/ai_analysis/quality_validation.py)
- [backend/api/content_planning/services/content_strategy/ai_analysis/strategy_analyzer.py](backend/api/content_planning/services/content_strategy/ai_analysis/strategy_analyzer.py)
- [backend/api/content_planning/services/content_strategy/autofill/ai_structured_autofill.py](backend/api/content_planning/services/content_strategy/autofill/ai_structured_autofill.py)
- [backend/api/content_planning/services/content_strategy/core/strategy_service.py](backend/api/content_planning/services/content_strategy/core/strategy_service.py)
- [backend/api/content_planning/services/enhanced_strategy_db_service.py](backend/api/content_planning/services/enhanced_strategy_db_service.py)
- [backend/api/content_planning/services/enhanced_strategy_service.py](backend/api/content_planning/services/enhanced_strategy_service.py)
- [backend/models/enhanced_strategy_models.py](backend/models/enhanced_strategy_models.py)
- [backend/models/monitoring_models.py](backend/models/monitoring_models.py)
- [backend/services/ai_quality_analysis_service.py](backend/services/ai_quality_analysis_service.py)
- [docs/cs1-content-strategy-audit.md](docs/cs1-content-strategy-audit.md)
- [docs/cs3-strategy-crud-audit.md](docs/cs3-strategy-crud-audit.md)
- [frontend/src/components/ContentPlanningDashboard/ContentPlanningDashboard.tsx](frontend/src/components/ContentPlanningDashboard/ContentPlanningDashboard.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder.tsx](frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/CopilotActions.tsx](frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/CopilotActions.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/StrategicInputField.tsx](frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/StrategicInputField.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/CategoryDetailView.tsx](frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/CategoryDetailView.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/CategoryList.tsx](frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/CategoryList.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/ProgressTracker.tsx](frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/ProgressTracker.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/utils/categoryHelpers.tsx](frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/utils/categoryHelpers.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/utils/educationalContent.ts](frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/utils/educationalContent.ts)
- [frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/DataTransparencyPanel.tsx](frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/DataTransparencyPanel.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/EnhancedPerformanceVisualization.tsx](frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/EnhancedPerformanceVisualization.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/EnhancedStrategyActivationButton.tsx](frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/EnhancedStrategyActivationButton.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/MetricTransparencyCard.tsx](frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/MetricTransparencyCard.tsx)
- [frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/TrendAnalysis.tsx](frontend/src/components/ContentPlanningDashboard/components/StrategyIntelligence/components/TrendAnalysis.tsx)
- [frontend/src/components/ContentPlanningDashboard/tabs/AnalyticsTab.tsx](frontend/src/components/ContentPlanningDashboard/tabs/AnalyticsTab.tsx)
- [frontend/src/services/contentPlanningApi.ts](frontend/src/services/contentPlanningApi.ts)
- [frontend/src/services/navigationOrchestrator.ts](frontend/src/services/navigationOrchestrator.ts)
- [frontend/src/services/strategyMonitoringApi.ts](frontend/src/services/strategyMonitoringApi.ts)
- [frontend/src/stores/enhancedStrategyStore.ts](frontend/src/stores/enhancedStrategyStore.ts)

</details>



## Purpose & Scope

The Content Planning & Strategy Engine provides the core backend services, REST/streaming endpoints, and frontend user interfaces required to build, autofill, validate, and analyze 30+ enterprise content strategy metrics. It bridges onboarding data, semantic intelligence, and AI-driven recommendations into structured content calendars and execution roadmaps.

Sources: `backend/api/content_planning/services/enhanced_strategy_service.py:1-40]`, `backend/api/content_planning/api/content_strategy/endpoints/strategy_crud.py:1-65]()`

---

## Backend Architecture & Database Layer

The persistence and database access layer for content strategies is anchored by `EnhancedStrategyDBService` and orchestrated via `EnhancedStrategyService`.

### Enhanced Strategy DB Service (`EnhancedStrategyDBService`)
Defined in `backend/api/content_planning/services/enhanced_strategy_db_service.py:19-23]`, `EnhancedStrategyDBService` manages multi-tenant data safety by enforcing strict user ownership checks.
* `get_enhanced_strategy(strategy_id, user_id)`: Loads strategies filtered by `user_id`, logging warnings and returning `None` on cross-tenant access attempts [backend/api/content_planning/services/enhanced_strategy_db_service.py:25-55]().
* `create_enhanced_strategy(strategy_data)`: Remaps public JSON dictionary payloads (`performance_metrics`) to SQLAlchemy model attributes (`performance_metrics_data`) to prevent collision with relationship slots [backend/api/content_planning/services/enhanced_strategy_db_service.py:73-95]().
* `update_enhanced_strategy(strategy_id, update_data, user_id)`: Enforces ownership checks and applies updates safely [backend/api/content_planning/services/enhanced_strategy_db_service.py:96-141]().

### Strategy CRUD Endpoints & Security Whitelists
The FastAPI routers in `backend/api/content_planning/api/content_strategy/endpoints/strategy_crud.py:65-68]()` expose operations with security hardening:
* Mass-assignment protection is enforced using an explicit `ALLOWED_UPDATE_FIELDS` whitelist (`frozenset`) which blocks modification of system columns (`id`, `user_id`, `created_at`) [backend/api/content_planning/api/content_strategy/endpoints/strategy_crud.py:32-63]().
* Endpoints extract the authenticated `clerk_user_id` from the request context via `get_current_user` dependencies and override request bodies to prevent tenant spoofing [backend/api/content_planning/api/content_strategy/endpoints/strategy_crud.py:76-88]().

Sources: `backend/api/content_planning/services/enhanced_strategy_db_service.py:1-164]`, `backend/api/content_planning/api/content_strategy/endpoints/strategy_crud.py:1-140]()`

```mermaid
graph TD
    Client[ClientBrowserRequest] -->|HTTP PUT /strategies/{id}| Route[update_content_strategy]
    Route -->|Depends get_current_user| Auth[ClerkAuthMiddleware]
    Auth -->|Extract clerk_user_id| Route
    Route -->|Validate update_data keys| Whitelist{ALLOWED_UPDATE_FIELDS}
    Whitelist -->|Valid Fields Only| DBService[EnhancedStrategyDBService]
    DBService -->|Query strategy & verify user_id| SQL[(EnhancedContentStrategy)]
    SQL -->|Commit & Refresh| DBService
    DBService -->|Return Strategy Record| Route
    Route -->|JSON Response| Client

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `backend/api/content_planning/api/content_strategy/endpoints/strategy_crud.py:25-140]`, `backend/api/content_planning/services/enhanced_strategy_db_service.py:96-141]()`

---

## AI Generation & Analysis Pipeline

AI intelligence within the strategy engine is powered by `StrategyAnalyzer` and background generation tasks.

### Strategy Analyzer (`StrategyAnalyzer`)
`StrategyAnalyzer` (defined in `backend/api/content_planning/services/content_strategy/ai_analysis/strategy_analyzer.py:17-21]`) executes multi-prompt analyses across five distinct pillars:
1. Comprehensive strategy
2. Audience intelligence
3. Competitive intelligence
4. Performance optimization
5. Content calendar optimization

The method `generate_comprehensive_ai_recommendations(strategy, db, user_id)` validates subscription tiers against `user_id`, iterates through analysis types, stores results in `EnhancedAIAnalysisResult`, and derives high-level strategic scores, market positioning, competitive advantages, and risks [backend/api/content_planning/services/content_strategy/ai_analysis/strategy_analyzer.py:38-128]().

### Asynchronous Streaming & TTL Guards
Streaming endpoints (`backend/api/content_planning/api/content_strategy/endpoints/streaming_endpoints.py:60-118]()`) deliver Server-Sent Events (SSE) for strategies and strategic intelligence updates. Concurrently, asynchronous task polling in `ai_generation_endpoints.py` implements memory leak protections via `TASK_STATUS_TTL_SECONDS = 3600` and `_prune_expired_tasks()` to clean up completed or stale execution entries from worker processes [backend/api/content_planning/api/content_strategy/endpoints/ai_generation_endpoints.py:33-70]().

Sources: `backend/api/content_planning/services/content_strategy/ai_analysis/strategy_analyzer.py:1-144]`, `backend/api/content_planning/api/content_strategy/endpoints/ai_generation_endpoints.py:33-70]`, `backend/api/content_planning/api/content_strategy/endpoints/streaming_endpoints.py:60-118]()`

```mermaid
graph TD
    API[generate_comprehensive_strategy] -->|Trigger Config| GenConfig[StrategyGenerationConfig]
    GenConfig -->|Context & Onboarding Data| GenEngine[AIStrategyGenerator]
    GenEngine -->|Invoke Prompts| Analyzer[StrategyAnalyzer]
    Analyzer -->|5 Specialized Prompts| AIModel[LLMGateway]
    AIModel -->|Parse JSON Response| Results[EnhancedAIAnalysisResult]
    Results -->|Commit to DB Session| DB[(EnhancedContentStrategy)]
    DB -->|Notify SSE Stream| Streaming[stream_strategic_intelligence]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `backend/api/content_planning/services/content_strategy/ai_analysis/strategy_analyzer.py:38-128]`, `backend/api/content_planning/api/content_strategy/endpoints/ai_generation_endpoints.py:82-135]()`

---

## Frontend Strategy Builder UI & State Management

The frontend interface for content planning is anchored by `ContentStrategyBuilder.tsx` and supported by specialized child components and Zustand stores.

### Content Strategy Builder (`ContentStrategyBuilder.tsx`)
Located at `frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder.tsx:58]`, this component orchestrates 30+ form fields across business, audience, competitive, and content pillars.
* **Stores**: Consumes `useStrategyBuilderStore()` for form data mutations, validation, autofill, and field state, alongside `useEnhancedStrategyStore()` for AI generation progress and transparency panels [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder.tsx:62-105]().
* **CopilotKit Integration**: Exposes form state context and field definitions via `useCopilotReadable` and registers contextual actions using `useCopilotActions()` [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder.tsx:108, 168-181]().

### Category Detail View (`CategoryDetailView.tsx`)
`CategoryDetailView` (`frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/CategoryDetailView.tsx:93]`) renders active category fields, confidence scores, auto-population indicators, and educational info dialogs (`EducationalInfoDialog`) powered by motion animations and material UI grids [frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/CategoryDetailView.tsx:31-91, 145-204]().

Sources: `frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder.tsx:1-181]`, `frontend/src/components/ContentPlanningDashboard/components/ContentStrategyBuilder/components/CategoryDetailView.tsx:1-204]()`

---

# Page: SEO Dashboard & SEO Tools

# SEO Dashboard & SEO Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/seo_dashboard.py](backend/api/seo_dashboard.py)
- [backend/models/semantic_health_check.py](backend/models/semantic_health_check.py)
- [backend/models/semantic_monitoring_snapshot.py](backend/models/semantic_monitoring_snapshot.py)
- [backend/routers/seo_tools.py](backend/routers/seo_tools.py)
- [backend/services/analytics/handlers/gsc_handler.py](backend/services/analytics/handlers/gsc_handler.py)
- [backend/services/gsc_brainstorm_service.py](backend/services/gsc_brainstorm_service.py)
- [backend/services/intelligence/monitoring/semantic_dashboard.py](backend/services/intelligence/monitoring/semantic_dashboard.py)
- [backend/services/onboarding/progress_service.py](backend/services/onboarding/progress_service.py)
- [backend/services/scheduler/core/check_cycle_handler.py](backend/services/scheduler/core/check_cycle_handler.py)
- [backend/services/scheduler/executors/onboarding_full_website_analysis_executor.py](backend/services/scheduler/executors/onboarding_full_website_analysis_executor.py)
- [backend/services/seo/dashboard_service.py](backend/services/seo/dashboard_service.py)
- [backend/services/seo_tools/README.md](backend/services/seo_tools/README.md)
- [backend/services/seo_tools/__init__.py](backend/services/seo_tools/__init__.py)
- [backend/services/seo_tools/content_strategy_service.py](backend/services/seo_tools/content_strategy_service.py)
- [backend/services/seo_tools/enterprise_seo_service.py](backend/services/seo_tools/enterprise_seo_service.py)
- [backend/services/seo_tools/image_alt_service.py](backend/services/seo_tools/image_alt_service.py)
- [backend/services/seo_tools/meta_description_service.py](backend/services/seo_tools/meta_description_service.py)
- [backend/services/seo_tools/pagespeed_service.py](backend/services/seo_tools/pagespeed_service.py)
- [backend/services/seo_tools/sitemap_service.py](backend/services/seo_tools/sitemap_service.py)
- [backend/services/sitemap_benchmark_dedup.py](backend/services/sitemap_benchmark_dedup.py)
- [backend/tests/test_sif4_p0_foundation.py](backend/tests/test_sif4_p0_foundation.py)
- [backend/tests/test_sitemap_retry_and_dedup.py](backend/tests/test_sitemap_retry_and_dedup.py)
- [docs-site/docs/features/seo-dashboard/competitive-analysis.md](docs-site/docs/features/seo-dashboard/competitive-analysis.md)
- [docs-site/docs/features/seo-dashboard/index.md](docs-site/docs/features/seo-dashboard/index.md)
- [docs-site/docs/features/seo-dashboard/overview.md](docs-site/docs/features/seo-dashboard/overview.md)
- [docs-site/docs/features/seo-dashboard/phase2a-complete-guide.md](docs-site/docs/features/seo-dashboard/phase2a-complete-guide.md)
- [docs-site/docs/features/seo-dashboard/quick-start.md](docs-site/docs/features/seo-dashboard/quick-start.md)
- [docs-site/docs/features/seo-dashboard/tools-reference.md](docs-site/docs/features/seo-dashboard/tools-reference.md)
- [docs-site/docs/features/seo-dashboard/workflows-guide.md](docs-site/docs/features/seo-dashboard/workflows-guide.md)
- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/api/gsc.ts](frontend/src/api/gsc.ts)
- [frontend/src/api/seoDashboard.ts](frontend/src/api/seoDashboard.ts)
- [frontend/src/components/LinkedInWriter/components/GrowthEngine/GrowthEnginePanel.tsx](frontend/src/components/LinkedInWriter/components/GrowthEngine/GrowthEnginePanel.tsx)
- [frontend/src/components/MainDashboard/MainDashboard.tsx](frontend/src/components/MainDashboard/MainDashboard.tsx)
- [frontend/src/components/SEODashboard/SEODashboard.tsx](frontend/src/components/SEODashboard/SEODashboard.tsx)
- [frontend/src/components/SEODashboard/components/GSCLoginButton.tsx](frontend/src/components/SEODashboard/components/GSCLoginButton.tsx)
- [frontend/src/components/shared/BackgroundJobManager.tsx](frontend/src/components/shared/BackgroundJobManager.tsx)
- [frontend/src/components/shared/BingInsightsCard.tsx](frontend/src/components/shared/BingInsightsCard.tsx)
- [frontend/tsconfig.json](frontend/tsconfig.json)

</details>



### Purpose and Scope
This document covers the technical architecture, API design, backend intelligence services, specialized SEO tools, and frontend integration for ALwrity's SEO Dashboard and SEO analysis pipelines. It details how the system coordinates real-time semantic monitoring (`RealTimeSemanticMonitor`), GSC/Bing telemetry, sitemap analysis, meta-tag generation, and enterprise SEO auditing through FastAPI routers and React UI components.

Sources: [backend/api/seo_dashboard.py:1-38](), [backend/services/intelligence/monitoring/semantic_dashboard.py:1-15]()

---

## 1. SEO Dashboard API & Routing Layer

The SEO Dashboard backend is structured around the FastAPI router prefixed with `/api/seo-dashboard` [backend/api/seo_dashboard.py:37](). It exposes endpoints for health scores, metric telemetry, platform connectivity status (GSC, Bing, GA), SIF indexing health, and strategic insights.

### Key Data Structures and Models
The API relies on Pydantic models to enforce strict schema validation for telemetry metrics and health reporting:
- `SEOHealthScore`: Encapsulates overall score, percentage change, trend direction ("up"/"down"), and label [backend/api/seo_dashboard.py:43-49]().
- `SEOMetric`: Tracks quantitative metrics (traffic, rankings, mobile speed, keywords) with change deltas and color codes [backend/api/seo_dashboard.py:50-56]().
- `PlatformStatus`: Reports external provider sync states [backend/api/seo_dashboard.py:57-62]().
- `AIInsight`: Delivers prioritized actionable recommendations [backend/api/seo_dashboard.py:63-69]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        Router["APIRouter /api/seo-dashboard\n(backend/api/seo_dashboard.py)"]
        Analyzer["ComprehensiveSEOAnalyzer\n(services/seo_analyzer)"]
        Monitor["RealTimeSemanticMonitor\n(services/intelligence/monitoring/semantic_dashboard.py)"]
        GSC["GSCService & GSCBrainstormService\n(services/gsc_service.py)"]
    end

    Client["Frontend SEODashboard.tsx"] -->|HTTP GET /health| Router
    Client -->|HTTP GET /sif-health| Router
    Router --> Analyzer
    Router --> Monitor
    Router --> GSC
```
Sources: [backend/api/seo_dashboard.py:37-81](), [backend/services/intelligence/monitoring/semantic_dashboard.py:64-114]()

---

## 2. Real-Time Semantic Intelligence & Monitoring

ALwrity integrates a real-time semantic monitoring engine (`RealTimeSemanticMonitor`) that evaluates content freshness, semantic diversity, and competitor positioning.

### Implementation and Singleton Caching
To avoid expensive re-instantiations of `TxtaiIntelligenceService` and `SIFIntegrationService` on every request, monitors are managed via a cached singleton pattern (`semantic_dashboard_api`) [backend/services/scheduler/core/check_cycle_handler.py:19-21]().

If a user lacks an onboarding session (`has_onboarding_session(user_id)` evaluates to `False`), `RealTimeSemanticMonitor` skips heavyweight vector indexing and returns a canonical `not_available` semantic health status [backend/services/intelligence/monitoring/semantic_dashboard.py:79-135]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        CheckFunc["check_semantic_health()\n(semantic_dashboard.py)"]
        MonitorClass["RealTimeSemanticMonitor\n(semantic_dashboard.py)"]
        TxtaiService["TxtaiIntelligenceService\n(txtai_service.py)"]
        DBCheck["has_onboarding_session()\n(services/database.py)"]
    end

    CheckFunc --> DBCheck
    DBCheck -->|False| ReturnNA["Return status='not_available'"]
    DBCheck -->|True| MonitorClass
    MonitorClass --> TxtaiService
    TxtaiService --> MetricOut["SemanticHealthMetric"]
```
Sources: [backend/services/intelligence/monitoring/semantic_dashboard.py:64-135](), [backend/services/scheduler/core/check_cycle_handler.py:19-45]()

---

## 3. Analytics Platforms: Google Search Console & Bing Integration

Platform analytics telemetry aggregates data from Google Search Console (GSC), Google Analytics, and Bing Webmaster Tools [backend/api/seo_dashboard.py:168-187](). 

### Synchronization and Token Health
- **GSC & Bing Handlers**: Handled via OAuth connectors (`useBingOAuth`, `useGSCConnection`) and backend analyzer services (`GSCAnalyzerService`, `GSCBrainstormService`) [backend/api/seo_dashboard.py:30-33](), [frontend/src/components/SEODashboard/SEODashboard.tsx:100-101]().
- **Token Monitoring**: Tracks expired tokens, last sync timestamps, and total cached data points to alert users when re-authentication is required [frontend/src/components/SEODashboard/SEODashboard.tsx:106-114]().

Sources: [backend/api/seo_dashboard.py:168-187](), [frontend/src/components/SEODashboard/SEODashboard.tsx:99-114]()

---

## 4. Specialized SEO Tools & Services

Specialized SEO tools are routed under `/api/seo` [backend/routers/seo_tools.py:41]() and backed by dedicated service modules in `backend/services/seo_tools/`.

### Sitemap Service Architecture
The `SitemapService` parses XML sitemaps, index feeds, and compressed `.gz` archives to extract publication trends and URL structures [backend/services/seo_tools/sitemap_service.py:8-20](). 

To prevent upstream rate-limiting (`HTTP 429`/`436`) and socket exhaustion during bulk page crawls, the sitemap service implements two safety mechanisms:
1. **Concurrency Semaphore**: A global `asyncio.Semaphore(4)` limits simultaneous HTTP requests [backend/services/seo_tools/sitemap_service.py:33]().
2. **Exponential Backoff with Full Jitter**: Transient network failures trigger retries using randomized exponential backoff delays [backend/services/seo_tools/sitemap_service.py:43-53]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        RouterTool["Router /api/seo\n(backend/routers/seo_tools.py)"]
        SitemapSvc["SitemapService\n(backend/services/seo_tools/sitemap_service.py)"]
        Semaphore["_sitemap_fetch_semaphore\n(Semaphore = 4)"]
        Retry["_compute_retry_delay()\n(Full Jitter Backoff)"]
    end

    RouterTool --> SitemapSvc
    SitemapSvc --> Semaphore
    Semaphore -->|Rate Limit / 429| Retry
    Retry --> SitemapSvc
```
Sources: [backend/routers/seo_tools.py:41](), [backend/services/seo_tools/sitemap_service.py:25-54]()

---

## 5. Frontend SEO Dashboard & Copilot Integration

The frontend presentation layer is anchored by `SEODashboard.tsx`, which manages enterprise SEO analysis tabs, competitor intelligence, and Copilot context synchronization [frontend/src/components/SEODashboard/SEODashboard.tsx:78-159]().

### Polling Optimization and State Management
- **SIF Health Polling**: `MainDashboard.tsx` polls `/api/seo-dashboard/sif-health` on a 60-second interval, but automatically suspends polling when `has_task === false` to eliminate redundant network overhead [frontend/src/components/MainDashboard/MainDashboard.tsx:132-165]().
- **Copilot Synchronization**: Analysis payloads are pushed directly into `useSEOCopilotStore` so that chat assistants have immediate access to current site scores and target URLs [frontend/src/components/SEODashboard/SEODashboard.tsx:151-159]().

Sources: [frontend/src/components/MainDashboard/MainDashboard.tsx:132-165](), [frontend/src/components/SEODashboard/SEODashboard.tsx:78-159]()

---

# Page: Backlink Outreach

# Backlink Outreach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/models/backlink_outreach_models.py](backend/models/backlink_outreach_models.py)
- [backend/routers/backlink_outreach.py](backend/routers/backlink_outreach.py)
- [backend/routers/wordpress.py](backend/routers/wordpress.py)
- [backend/services/backlink_outreach_models.py](backend/services/backlink_outreach_models.py)
- [backend/services/backlink_outreach_reply_monitor.py](backend/services/backlink_outreach_reply_monitor.py)
- [backend/services/backlink_outreach_scraper.py](backend/services/backlink_outreach_scraper.py)
- [backend/services/backlink_outreach_sender.py](backend/services/backlink_outreach_sender.py)
- [backend/services/backlink_outreach_service.py](backend/services/backlink_outreach_service.py)
- [backend/services/backlink_outreach_storage.py](backend/services/backlink_outreach_storage.py)
- [backend/services/integrations/wordpress_service.py](backend/services/integrations/wordpress_service.py)
- [frontend/src/api/backlinkOutreachApi.ts](frontend/src/api/backlinkOutreachApi.ts)
- [frontend/src/components/BacklinkOutreach/BacklinkOutreachDashboard.tsx](frontend/src/components/BacklinkOutreach/BacklinkOutreachDashboard.tsx)
- [frontend/src/components/SEODashboard/BacklinkOutreachModuleList.tsx](frontend/src/components/SEODashboard/BacklinkOutreachModuleList.tsx)
- [frontend/src/stores/backlinkOutreachStore.ts](frontend/src/stores/backlinkOutreachStore.ts)

</details>



## Purpose and Scope
Section 7.3 covers the Backlink Outreach subsystem within ALwrity, providing end-to-end guest post discovery, campaign management, lead tracking, policy validation, SMTP-based email outreach execution, IMAP reply monitoring, and the corresponding React frontend store and dashboard components.

---

## 1. Architecture & Component Topology

The backlink outreach architecture integrates FastAPI routers, modular backend services, SQLAlchemy persistence models, and a Zustand-backed React frontend interface.

```mermaid
graph TD
    subgraph "Frontend Layer"
        UI["BacklinkOutreachDashboard.tsx"] --> Store["backlinkOutreachStore.ts"]
        Store --> API["backlinkOutreachApi.ts"]
    end

    subgraph "FastAPI Routing Layer"
        API --> Router["backend/routers/backlink_outreach.py"]
    end

    subgraph "Backend Services Layer"
        Router --> Svc["BacklinkOutreachService"]
        Router --> Scraper["BacklinkOutreachScraper"]
        Router --> Storage["BacklinkOutreachStorageService"]
        Router --> Sender["BacklinkOutreachSender"]
        Router --> Monitor["BacklinkOutreachReplyMonitor"]
    end

    subgraph "Persistence Layer"
        Storage --> Models["backend/models/backlink_outreach_models.py"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class UI,Store,API,Router,Svc,Scraper,Storage,Sender,Monitor,Models default;
```
*Figure 1: Component topology bridging UI actions to backend services and database models.*

Sources: `backend/routers/backlink_outreach.py:40-40`, `backend/services/backlink_outreach_service.py:33-39`, `backend/services/backlink_outreach_storage.py:30-30`, `backend/services/backlink_outreach_sender.py:43-43`, `backend/services/backlink_outreach_reply_monitor.py:38-38`, `frontend/src/api/backlinkOutreachApi.ts:1-2`, `frontend/src/stores/backlinkOutreachStore.ts:76-76`, `frontend/src/components/BacklinkOutreach/BacklinkOutreachDashboard.tsx:93-93`.

---

## 2. Opportunity Discovery & Deep Scraping

The discovery subsystem locates guest-posting opportunities using specialized search queries combined with DuckDuckGo HTML scraping or Exa neural search.

### Discovery Pipeline
- **Query Generation**: `BacklinkOutreachService.generate_guest_post_queries()` builds targeted queries like `{keyword} + 'Guest Contributor'`, `{keyword} + 'Write for Us'`, and `{keyword} + 'Submit Guest Post'` [backend/services/backlink_outreach_service.py:41-54]().
- **DuckDuckGo HTML Search**: `BacklinkOutreachService.search_for_urls()` queries DuckDuckGo via `httpx` and parses results using `BeautifulSoup` (`div.result`, `a.result__a`) [backend/services/backlink_outreach_service.py:56-99]().
- **Deep Scraping & Exa Integration**: `BacklinkOutreachScraper.deep_discover()` checks Exa availability (`_is_exa_available()`), falling back to DuckDuckGo if necessary, and extracts contact info, word counts, and guest post guidelines [backend/services/backlink_outreach_scraper.py:35-52]().
- **Confidence Scoring**: `BacklinkOutreachService._score_confidence()` evaluates page titles and snippets against intent cues (`write for us`, `guest post`, `submit`) to calculate a confidence score between `0.0` and `1.0` [backend/services/backlink_outreach_service.py:155-160]().

Sources: `backend/services/backlink_outreach_service.py:41-160`, `backend/services/backlink_outreach_scraper.py:35-177`.

---

## 3. Campaign Management & Lead Persistence

Campaigns and leads are stored per-user in SQLite databases managed via SQLAlchemy sessions.

### Storage Service & Migrations
- **Table Provisioning**: `BacklinkOutreachStorageService._ensure_tables()` initializes tables using `Base.metadata.create_all()` and executes lightweight schema migrations for leads (`_migrate_lead_columns()`) [backend/services/backlink_outreach_storage.py:35-61]().
- **Campaign CRUD**: `create_campaign()`, `list_campaigns()`, and `get_campaign()` handle campaign lifecycles under tables like `backlink_campaigns` [backend/services/backlink_outreach_storage.py:63-130]() and `models/backlink_outreach_models.py:10-18]().
- **Lead Status Lifecycle**: Leads progress through specific valid statuses: `discovered`, `contacted`, `replied`, `placed`, `bounced`, and `unsubscribed` [backend/services/backlink_outreach_storage.py:11]().

```mermaid
graph LR
    Discovered["discovered"] -->|SendOutreach| Contacted["contacted"]
    Contacted -->|IMAP Reply| Replied["replied"]
    Replied -->|Manual Placement| Placed["placed"]
    Contacted -->|SMTP Bounce| Bounced["bounced"]
    Contacted -->|Opt-out| Unsubscribed["unsubscribed"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class Discovered,Contacted,Replied,Placed,Bounced,Unsubscribed default;
```
*Figure 2: Lead status state machine transition paths.*

Sources: `backend/services/backlink_outreach_storage.py:11-130`, `backend/models/backlink_outreach_models.py:10-34`.

---

## 4. Policy Validation, Sender Verification & SMTP Sending

Outreach emails are verified against compliance policies and dispatched securely through SMTP servers.

### Sender Verification & Dispatch
- **Alias Validation**: `BacklinkOutreachSender.validate_sender_alias()` checks requested sender addresses against configured SMTP credentials and allowed aliases (`SMTP_ALLOWED_FROM_EMAILS`) [backend/services/backlink_outreach_sender.py:74-101]().
- **SMTP Transport**: `BacklinkOutreachSender.send_email()` establishes a TLS-encrypted connection (`smtplib.SMTP`), handles authentication, constructs `MIMEMultipart` messages with unique `Message-ID` headers, and executes sends in a non-blocking background thread executor [backend/services/backlink_outreach_sender.py:103-158]().
- **Idempotency & Suppression**: `SentIdempotencyKey` and `SuppressedRecipient` models prevent duplicate sends and honor recipient opt-outs [backend/models/backlink_outreach_models.py:84-100]().

Sources: `backend/services/backlink_outreach_sender.py:43-165`, `backend/models/backlink_outreach_models.py:36-50,84-100`.

---

## 5. IMAP Reply Monitoring & Auto-Classification

Incoming recipient replies are monitored and categorized automatically via IMAP.

### Reply Polling & Classification
- **Inbox Polling**: `BacklinkOutreachReplyMonitor.poll_replies()` connects via `imaplib.IMAP4_SSL`, searches messages addressed to the sender, and parses raw MIME messages using `email.message_from_bytes` [backend/services/backlink_outreach_reply_monitor.py:50-100]().
- **Auto-Classification**: `BacklinkOutreachReplyMonitor._classify_reply()` scans email subjects and bodies against keyword lists to categorize responses into `interested`, `not_interested`, `out_of_office`, or standard `replied` statuses [backend/services/backlink_outreach_reply_monitor.py:149-165]().

Sources: `backend/services/backlink_outreach_reply_monitor.py:38-168`.

---

## 6. Frontend State Management & Dashboard UI

The user interface integrates API clients, Zustand state stores, and interactive dashboards.

### Store & UI Components
- **Zustand Store**: `useBacklinkOutreachStore` in `frontend/src/stores/backlinkOutreachStore.ts` manages campaigns, discovery results, outreach attempts, replies, analytics loading states, and API retry wrappers (`withRetry`) [frontend/src/stores/backlinkOutreachStore.ts:29-223]().
- **Dashboard Component**: `BacklinkOutreachDashboard` renders tabbed views for campaigns, lead discovery, campaign leads, email composition, and analytics charts powered by `recharts` [frontend/src/components/BacklinkOutreach/BacklinkOutreachDashboard.tsx:27-159]().

Sources: `frontend/src/api/backlinkOutreachApi.ts:1-289`, `frontend/src/stores/backlinkOutreachStore.ts:1-223`, `frontend/src/components/BacklinkOutreach/BacklinkOutreachDashboard.tsx:1-159`.

---

# Page: Main Dashboard & Team Activity

# Main Dashboard & Team Activity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/agents_api.py](backend/api/agents_api.py)
- [backend/api/onboarding_utils/step3_research_service.py](backend/api/onboarding_utils/step3_research_service.py)
- [backend/services/agent_activity_serializers.py](backend/services/agent_activity_serializers.py)
- [backend/services/agent_activity_service.py](backend/services/agent_activity_service.py)
- [backend/services/onboarding/database_service.py](backend/services/onboarding/database_service.py)
- [backend/services/subscription/monitoring_middleware.py](backend/services/subscription/monitoring_middleware.py)
- [frontend/src/components/MainDashboard/ContentLifecyclePillars.tsx](frontend/src/components/MainDashboard/ContentLifecyclePillars.tsx)
- [frontend/src/components/MainDashboard/components/AnalyticsInsights.tsx](frontend/src/components/MainDashboard/components/AnalyticsInsights.tsx)
- [frontend/src/components/MainDashboard/components/AnalyzePillarChips.tsx](frontend/src/components/MainDashboard/components/AnalyzePillarChips.tsx)
- [frontend/src/components/MainDashboard/components/CompactSidebar.tsx](frontend/src/components/MainDashboard/components/CompactSidebar.tsx)
- [frontend/src/components/MainDashboard/components/EngagePillarChips.tsx](frontend/src/components/MainDashboard/components/EngagePillarChips.tsx)
- [frontend/src/components/MainDashboard/components/EnhancedTodayChip.tsx](frontend/src/components/MainDashboard/components/EnhancedTodayChip.tsx)
- [frontend/src/components/MainDashboard/components/EnhancedTodayModal.tsx](frontend/src/components/MainDashboard/components/EnhancedTodayModal.tsx)
- [frontend/src/components/MainDashboard/components/TeamHuddleWidget.tsx](frontend/src/components/MainDashboard/components/TeamHuddleWidget.tsx)
- [frontend/src/components/MainDashboard/components/ToolsModal.tsx](frontend/src/components/MainDashboard/components/ToolsModal.tsx)
- [frontend/src/components/MainDashboard/components/WorkflowHeroSection.tsx](frontend/src/components/MainDashboard/components/WorkflowHeroSection.tsx)
- [frontend/src/components/billing/BillingOverview.tsx](frontend/src/components/billing/BillingOverview.tsx)
- [frontend/src/components/billing/CompactBillingDashboard.tsx](frontend/src/components/billing/CompactBillingDashboard.tsx)
- [frontend/src/components/billing/CostBreakdown.tsx](frontend/src/components/billing/CostBreakdown.tsx)
- [frontend/src/components/billing/UsageAlerts.tsx](frontend/src/components/billing/UsageAlerts.tsx)
- [frontend/src/components/billing/UsageTrends.tsx](frontend/src/components/billing/UsageTrends.tsx)
- [frontend/src/components/monitoring/SystemHealthIndicator.tsx](frontend/src/components/monitoring/SystemHealthIndicator.tsx)
- [frontend/src/components/shared/DashboardHeader.tsx](frontend/src/components/shared/DashboardHeader.tsx)
- [frontend/src/components/shared/SearchFilter.tsx](frontend/src/components/shared/SearchFilter.tsx)
- [frontend/src/components/shared/ToolCard.tsx](frontend/src/components/shared/ToolCard.tsx)
- [frontend/src/components/shared/styled.ts](frontend/src/components/shared/styled.ts)
- [frontend/src/components/shared/types.ts](frontend/src/components/shared/types.ts)
- [frontend/src/components/shared/utils.ts](frontend/src/components/shared/utils.ts)
- [frontend/src/hooks/useAgentHuddleFeed.ts](frontend/src/hooks/useAgentHuddleFeed.ts)
- [frontend/src/pages/ApprovalsPage.tsx](frontend/src/pages/ApprovalsPage.tsx)
- [frontend/src/pages/TeamActivityPage.tsx](frontend/src/pages/TeamActivityPage.tsx)
- [frontend/src/stores/seoCopilotStore.ts](frontend/src/stores/seoCopilotStore.ts)

</details>



## Purpose & Scope
This page details the implementation of ALwrity's central control plane: the **Main Dashboard**, Content Lifecycle Pillars, the Today task widget, the Team Activity huddle feed, and the specialized Agent Activity and Approvals pages. It covers both the React frontend components (`frontend/src/components/MainDashboard/`) and the FastAPI backend agent monitoring services (`backend/api/agents_api.py`, `backend/services/agent_activity_service.py`).

---

## 1. Main Dashboard Layout & Shell Architecture
The Main Dashboard serves as the primary entry point after authentication. It renders the global header (`DashboardHeader.tsx`), unified search and tool filters (`SearchFilter.tsx`), and the content generation studio grid.

The layout components manage first-visit states, progressive tooltips, workflow trigger controls, and dynamic category switching.

```mermaid
graph TD
    A["MainDashboardShell"] --> B["DashboardHeader.tsx:8-15"]
    A --> C["SearchFilter.tsx:18-30"]
    A --> D["ContentLifecyclePillars.tsx"]
    A --> E["TeamHuddleWidget.tsx:37-130"]
    B --> F["HeaderControls.tsx"]
    C --> G["ToolCategories (types.ts:33-35)"]
    
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,C,D,E,F,G codeEntity;
```
*Diagram 1: Main Dashboard Component Layout & Shell Architecture*

Sources:
- `frontend/src/components/shared/DashboardHeader.tsx:8-15`
- `frontend/src/components/shared/SearchFilter.tsx:18-30`
- `frontend/src/components/shared/types.ts:33-35`

---

## 2. Content Lifecycle Pillars & Today Widget Integration
ALwrity organizes marketing operations around content lifecycle pillars (e.g., *Engage*, *Analyze*, *Plan*, *Create*). Each pillar hosts progressive disclosure chips and the **Today Widget** (`EnhancedTodayChip.tsx`, `EnhancedTodayModal.tsx`).

The Today widget aggregates immediate action items, priority ratings, estimated completion times, and navigation/action callbacks. For example, `EngagePillarChips.tsx` and `AnalyzePillarChips.tsx` manage contextual task lists for responding to comments, reviewing analytics, and syncing strategies.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Pillar["Lifecycle Pillar Container"]
        TodayTask["Today Widget Task Item"]
    end
    subgraph "Code Entity Space"
        Engage["EngagePillarChips.tsx:22-75"]
        Analyze["AnalyzePillarChips.tsx:21-74"]
        TodayChip["EnhancedTodayChip.tsx"]
        TodayModal["EnhancedTodayModal.tsx"]
    end
    Pillar --> Engage
    Pillar --> Analyze
    Engage --> TodayChip
    Analyze --> TodayChip
    TodayChip --> TodayModal
    
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Engage,Analyze,TodayChip,TodayModal codeEntity;
```
*Diagram 2: Pillar Chip Rendering and Today Widget State Management*

Sources:
- `frontend/src/components/MainDashboard/components/EngagePillarChips.tsx:22-75`
- `frontend/src/components/MainDashboard/components/AnalyzePillarChips.tsx:21-74`

---

## 3. Team Activity Huddle Feed & Real-time Streaming
The **Team Activity** feature provides visibility into autonomous agent runs, telemetry events, and committee decisions. 

### Real-Time Data Flow
Frontend components utilize the `useAgentHuddleFeed` custom hook (`useAgentHuddleFeed.ts`) to maintain a live feed. The hook attempts Server-Sent Events (SSE) streaming via `/api/agents/huddle/stream` (`backend/api/agents_api.py`), gracefully falling back to interval polling (`/api/agents/huddle/feed`) with exponential backoff on failure or rate-limiting (`429`).

```mermaid
sequenceDiagram
    participant UI as "TeamHuddleWidget.tsx:37"
    participant Hook as "useAgentHuddleFeed.ts:45"
    participant FastAPI as "agents_api.py (FastAPI)"
    participant DB as "AgentActivityService (backend/services/agent_activity_service.py)"

    UI->>Hook: mount feed
    Hook->>FastAPI: GET /api/agents/huddle/feed
    FastAPI->>DB: query runs, events, alerts
    DB-->>FastAPI: serialized payload + cursor
    FastAPI-->>Hook: JSON snapshot
    Hook->>FastAPI: GET /api/agents/huddle/stream (SSE)
    FastAPI-->>Hook: event: heartbeat / run_update
    Hook->>UI: state update & timeline render
```
*Diagram 3: Huddle Feed Data Flow from Database to Live UI Widget*

Sources:
- `frontend/src/components/MainDashboard/components/TeamHuddleWidget.tsx:37-130`
- `frontend/src/hooks/useAgentHuddleFeed.ts:45-120`
- `backend/api/agents_api.py:119-153`
- `backend/services/agent_activity_service.py:80-140`

---

## 4. Agent Activity & Approvals Management Pages
Dedicated pages (`TeamActivityPage.tsx`, `ApprovalsPage.tsx`) offer advanced auditing and human-in-the-loop governance over autonomous agent decisions.

- **Team Activity Page (`TeamActivityPage.tsx`)**: Renders committee summaries, quality audit panels (`QualityAuditPanel`), trend signals (`TrendSignalsPanel`), and raw audit tables (`CommitteeAuditTable`) toggled via an `auditMode` state.
- **Approvals Page (`ApprovalsPage.tsx`)**: Inspects pending agent actions, risk scores, and approval requests requiring user sign-off before execution.

```mermaid
graph TD
    subgraph "Frontend Pages"
        TAP["TeamActivityPage.tsx:13-83"]
        AP["ApprovalsPage.tsx"]
    end
    subgraph "Components & Hooks"
        Feed["useAgentHuddleFeed.ts:45"]
        AuditTbl["CommitteeAuditTable.tsx"]
        AlertBnr["AlertBanner.tsx"]
        Summary["CommitteeSummary.tsx"]
    end
    TAP --> Feed
    TAP --> AuditTbl
    TAP --> AlertBnr
    TAP --> Summary
    Feed --> AP
    
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class TAP,AP,Feed,AuditTbl,AlertBnr,Summary codeEntity;
```
*Diagram 4: Team Activity and Governance Page Composition*

Sources:
- `frontend/src/pages/TeamActivityPage.tsx:13-83`
- `frontend/src/hooks/useAgentHuddleFeed.ts:45-84`

---

# Page: Integrations, Billing & Platform Services

# Integrations, Billing & Platform Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/assets_serving.py](backend/api/assets_serving.py)
- [backend/api/subscription/routes/plans.py](backend/api/subscription/routes/plans.py)
- [backend/services/integrations/bing_oauth.py](backend/services/integrations/bing_oauth.py)
- [backend/services/integrations/oauth_provider_base.py](backend/services/integrations/oauth_provider_base.py)
- [backend/services/integrations/wix_oauth.py](backend/services/integrations/wix_oauth.py)
- [backend/services/integrations/wordpress_oauth.py](backend/services/integrations/wordpress_oauth.py)
- [backend/services/oauth_token_monitoring_service.py](backend/services/oauth_token_monitoring_service.py)
- [backend/services/scheduler/executors/oauth_token_monitoring_executor.py](backend/services/scheduler/executors/oauth_token_monitoring_executor.py)
- [backend/services/subscription/pricing_service.py](backend/services/subscription/pricing_service.py)
- [backend/services/subscription/usage_tracking_service.py](backend/services/subscription/usage_tracking_service.py)
- [backend/tests/test_linkedin_oauth.py](backend/tests/test_linkedin_oauth.py)
- [backend/tests/test_oauth_token_monitoring_service.py](backend/tests/test_oauth_token_monitoring_service.py)
- [docs/cs4-oauth-base-class.md](docs/cs4-oauth-base-class.md)
- [frontend/src/components/shared/UsageDashboard.tsx](frontend/src/components/shared/UsageDashboard.tsx)
- [frontend/src/contexts/SubscriptionContext.tsx](frontend/src/contexts/SubscriptionContext.tsx)
- [frontend/src/hooks/useSubscriptionGuard.ts](frontend/src/hooks/useSubscriptionGuard.ts)
- [frontend/src/services/billingService.ts](frontend/src/services/billingService.ts)
- [frontend/src/types/billing.ts](frontend/src/types/billing.ts)

</details>



This page serves as a high-level overview of ALwrity's external platform integrations, OAuth authentication workflows, publishing targets, and subscription/billing services. As a parent page, it summarizes core architectural patterns and delegates deep technical specifics to dedicated child pages.

Sources: `backend/services/subscription/pricing_service.py:1-25`, `backend/services/oauth_token_monitoring_service.py:1-25`

---

## 8.1 OAuth & Publishing Integrations

ALwrity connects to various external platforms for publishing content and retrieving SEO analytics (such as Google Search Console, Bing Webmaster Tools, WordPress, Wix, YouTube, and LinkedIn). 

Core authentication logic is centralized around `OAuthProviderBase` [backend/services/integrations/oauth_provider_base.py](), which provides token encryption (via Fernet), automatic plaintext migration, and database persistence helpers. Individual platform services—such as `WixOAuthService` [backend/services/integrations/wix_oauth.py](), `WordPressOAuthService` [backend/services/integrations/wordpress_oauth.py](), and `BingOAuthService` [backend/services/integrations/bing_oauth.py]()—implement platform-specific authorization URLs, PKCE verification, and callback handlers.

Background validation of connected accounts is handled by `oauth_token_monitoring_service.py` [backend/services/oauth_token_monitoring_service.py](), which runs per-platform checks (`_check_gsc`, `_check_bing`, `_check_wordpress`, `_check_wix`, `_check_youtube`, `_check_linkedin`) to maintain active connection states.

For comprehensive details on OAuth provider implementations, token encryption, and publisher pipelines, see [OAuth & Publishing Integrations](#8.1).

```mermaid
graph TD
    subcode[Code Entity Space]
    A["OAuthProviderBase"] --> B["WixOAuthService"]
    A --> C["WordPressOAuthService"]
    A --> D["BingOAuthService"]
    E["oauth_token_monitoring_service.py"] --> F["_check_gsc"]
    E --> G["_check_bing"]
    E --> H["_check_wordpress"]
    E --> I["_check_wix"]
```
Sources: `backend/services/integrations/oauth_provider_base.py:1-30`, `backend/services/integrations/wix_oauth.py:16-35`, `backend/services/integrations/wordpress_oauth.py:18-35`, `backend/services/oauth_token_monitoring_service.py:105-112`

---

## 8.2 Subscription, Usage Tracking & Billing

Platform monetization, API quota enforcement, and tier-based feature gating are controlled by the subscription and billing subsystem. 

Pricing structures and plan tier limits (Free, Basic, Pro, Enterprise) are defined in `PricingService` [backend/services/subscription/pricing_service.py]() and mapped to database models (`SubscriptionPlan`, `UserSubscription`, `APIProviderPricing`). Runtime consumption and cost aggregation are monitored by `UsageTrackingService` [backend/services/subscription/usage_tracking_service.py](), which records provider calls, token counts, and calculates billing periods.

On the frontend, user subscription status is managed globally through `SubscriptionContext` [frontend/src/contexts/SubscriptionContext.tsx](), enforcing feature access via hooks like `useSubscriptionGuard` [frontend/src/hooks/useSubscriptionGuard.ts](). Billing API communications are coordinated by `billingService.ts` [frontend/src/services/billingService.ts]().

For detailed information on Stripe checkout integrations, quota validation middleware, usage dashboards, and pricing tiers, see [Subscription, Usage Tracking & Billing](#8.2).

```mermaid
graph TD
    subcode2[Code Entity Space]
    A2["PricingService"] --> B2["SubscriptionPlan"]
    A2 --> C2["UserSubscription"]
    D2["UsageTrackingService"] --> E2["APIUsageLog"]
    D2 --> F2["UsageSummary"]
    G2["SubscriptionContext.tsx"] --> H2["billingService.ts"]
```
Sources: `backend/services/subscription/pricing_service.py:137-145`, `backend/services/subscription/usage_tracking_service.py:56-65`, `frontend/src/contexts/SubscriptionContext.tsx:66-85`, `frontend/src/services/billingService.ts:39-46`

---

# Page: OAuth & Publishing Integrations

# OAuth & Publishing Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/wix_routes.py](backend/api/wix_routes.py)
- [backend/env_template.txt](backend/env_template.txt)
- [backend/routers/gsc_auth.py](backend/routers/gsc_auth.py)
- [backend/routers/wordpress_oauth.py](backend/routers/wordpress_oauth.py)
- [backend/services/analytics/opportunity_scorer.py](backend/services/analytics/opportunity_scorer.py)
- [backend/services/gsc_service.py](backend/services/gsc_service.py)
- [backend/services/integrations/bing_oauth.py](backend/services/integrations/bing_oauth.py)
- [backend/services/integrations/oauth_callback_utils.py](backend/services/integrations/oauth_callback_utils.py)
- [backend/services/integrations/oauth_provider_base.py](backend/services/integrations/oauth_provider_base.py)
- [backend/services/integrations/wix/blog.py](backend/services/integrations/wix/blog.py)
- [backend/services/integrations/wix/blog_publisher.py](backend/services/integrations/wix/blog_publisher.py)
- [backend/services/integrations/wix_oauth.py](backend/services/integrations/wix_oauth.py)
- [backend/services/integrations/wordpress_oauth.py](backend/services/integrations/wordpress_oauth.py)
- [backend/services/oauth_token_monitoring_service.py](backend/services/oauth_token_monitoring_service.py)
- [backend/services/scheduler/executors/oauth_token_monitoring_executor.py](backend/services/scheduler/executors/oauth_token_monitoring_executor.py)
- [backend/services/seo_tools/serp_gap_service.py](backend/services/seo_tools/serp_gap_service.py)
- [backend/services/seo_tools/serpbase_service.py](backend/services/seo_tools/serpbase_service.py)
- [backend/services/wix_service.py](backend/services/wix_service.py)
- [backend/tests/test_linkedin_oauth.py](backend/tests/test_linkedin_oauth.py)
- [backend/tests/test_oauth_token_monitoring_service.py](backend/tests/test_oauth_token_monitoring_service.py)
- [docs/cs4-oauth-base-class.md](docs/cs4-oauth-base-class.md)
- [frontend/env_template.txt](frontend/env_template.txt)
- [frontend/src/components/BlogWriter/BlogWriterUtils/PublishContent.tsx](frontend/src/components/BlogWriter/BlogWriterUtils/PublishContent.tsx)
- [frontend/src/utils/linkedInOAuthConnect.ts](frontend/src/utils/linkedInOAuthConnect.ts)

</details>



## Purpose and Scope
This document details the technical implementation of external platform authentications, secure token persistence, OAuth callback mechanics, background token health monitoring, and multi-platform content publishing engines within ALwrity. It covers the shared `OAuthProviderBase` abstraction, per-platform flows for Wix, WordPress, Bing, LinkedIn, Google Search Console (GSC), and YouTube, as well as secure cross-window communication utilities (`postMessage`) and background task scheduling.

---

## 1. OAuth Provider Base Architecture
ALwrity decouples common OAuth lifecycle requirements—such as token encryption at rest, database table initialization, and legacy plaintext token migration—into a shared base class: `OAuthProviderBase` located in `backend/services/integrations/oauth_provider_base.py`.

Each platform-specific OAuth service (e.g., `WixOAuthService` [backend/services/integrations/wix_oauth.py:16-18](), `WordPressOAuthService` [backend/services/integrations/wordpress_oauth.py:18-19](), and `LinkedInOAuthService`) inherits from `OAuthProviderBase`. 

### Key Responsibilities:
- **Encryption at Rest:** Uses `cryptography.fernet.Fernet` driven by `resolve_encryption_key()` [backend/services/integrations/oauth_provider_base.py:1-40]() which checks platform-specific environment variables (e.g., `WIX_TOKEN_ENCRYPTION_KEY`, `WORDPRESS_TOKEN_ENCRYPTION_KEY`) with a fallback to `OAUTH_TOKEN_ENCRYPTION_KEY`.
- **Tenant Isolation:** Resolves user-specific SQLite database paths via `get_user_db_path(user_id)` [backend/services/database.py:1-50](), ensuring complete token isolation across multi-tenant workspaces.
- **Plaintext Migration:** Automatically detects unencrypted legacy access/refresh tokens upon retrieval and transparently encrypts them into the database using concrete SQL fragments defined on subclasses (e.g., `_select_plaintext_tokens_sql` and `_update_token_sql`) [backend/services/integrations/wix_oauth.py:20-26]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["OAuthProviderBase<br/>backend/services/integrations/oauth_provider_base.py"] --> B["WixOAuthService<br/>backend/services/integrations/wix_oauth.py"]
    A --> C["WordPressOAuthService<br/>backend/services/integrations/wordpress_oauth.py"]
    A --> D["LinkedInOAuthService<br/>backend/services/integrations/linkedin_oauth.py"]
    B --> E["resolve_encryption_key()<br/>Fernet Cipher"]
    C --> E
    D --> E
    B --> F["get_user_db_path(user_id)<br/>SQLite Multi-Tenant DB"]
    C --> F
    D --> F
    end
```
*Figure 1: Class hierarchy and shared utilities for OAuth persistence.*

Sources: `backend/services/integrations/oauth_provider_base.py:1-120]`, `backend/services/integrations/wix_oauth.py:16-35]`, `backend/services/integrations/wordpress_oauth.py:18-50]()`

---

## 2. Platform OAuth & Authentication Flows

### Wix OAuth Flow
Wix integration uses OAuth2 with PKCE (Proof Key for Code Exchange). 
- **Authorization URL Generation:** `WixService.get_authorization_url()` [backend/services/wix_service.py:43-57]() delegates to `WixAuthService`, generating a secure authorization endpoint with required blog scopes (`BLOG.CREATE-DRAFT`, `BLOG.PUBLISH-POST`) [backend/services/wix_service.py:79-88]() and a `code_challenge`.
- **PKCE Verification:** `WixOAuthService` maintains a `wix_oauth_pkce_states` table to store code verifiers with short TTLs (default 10 minutes) [backend/services/integrations/wix_oauth.py:59-74](). When the callback hits backend routes, `consume_pkce_verifier()` validates and invalidates the verifier atomically [backend/services/integrations/wix_oauth.py:118-146]().
- **Error Mapping:** `backend/api/wix_routes.py` maps low-level `requests.HTTPError` and custom `WixAPIError` instances to actionable HTTP status codes (401, 403, 429, 502) with clear user remediation steps [backend/api/wix_routes.py:44-143]().

### WordPress.com OAuth Flow
WordPress integration is managed by `WordPressOAuthService` [backend/services/integrations/wordpress_oauth.py:18-50]() and exposed through `backend/routers/wordpress_oauth.py`.
- **State Generation:** Generates a composite state string `user_id:random_token` stored in `wordpress_oauth_states` [backend/services/integrations/wordpress_oauth.py:98-113]().
- **Scopes:** Requests `global` scope against `https://public-api.wordpress.com/oauth2/authorize` to enable programmatic blog post creation and media uploads [backend/services/integrations/wordpress_oauth.py:115-125]().

### Google Search Console (GSC) & Bing Webmaster Flows
- **GSC Service:** `GSCService` [backend/services/gsc_service.py:19-48]() loads client configs from environment variables (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`) or fallback credential JSON files [backend/services/gsc_service.py:49-91](). Credentials and data caches are partitioned per user in SQLite tables (`gsc_credentials`, `gsc_data_cache`, `gsc_oauth_states`) [backend/services/gsc_service.py:96-146]().
- **Bing OAuth:** Managed via `BingOAuthService` handling token exchange, storage, and status checks.

### LinkedIn Integration (Zernio / Unipile)
LinkedIn publishing relies on Unipile/Zernio OAuth connectors [frontend/src/utils/linkedInOAuthConnect.ts:1-60](). 
- **Popup Flow:** `connectWithLinkedInOAuth()` opens the authorization URL in a controlled popup window, falling back to a full-page redirect if blocked [frontend/src/utils/linkedInOAuthConnect.ts:151-162]().
- **Polling & Verification:** Polls connection status endpoints (`verifyConnected`) alongside `window.postMessage` listeners to catch asynchronous webhooks or sync completions after popup closure [frontend/src/utils/linkedInOAuthConnect.ts:106-171]().

Sources: `backend/services/wix_service.py:43-136]`, `backend/services/integrations/wix_oauth.py:59-146]`, `backend/api/wix_routes.py:44-143]`, `backend/services/integrations/wordpress_oauth.py:90-135]`, `backend/services/gsc_service.py:49-146]`, `frontend/src/utils/linkedInOAuthConnect.ts:61-207]()`

---

## 3. OAuth Callbacks & Security Utilities
To securely communicate OAuth success or failure back to the parent window or opener tab, ALwrity employs specialized helper utilities located in `backend/services/integrations/oauth_callback_utils.py`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["backend/api/wix_routes.py<br/>or wordpress routes"] --> B["build_oauth_callback_html()<br/>backend/services/integrations/oauth_callback_utils.py"]
    B --> C["trusted_frontend_origin()<br/>Evaluates OAUTH_CALLBACK_ALLOWED_ORIGINS"]
    C --> D["window.postMessage(payload, targetOrigin)"]
    D --> E["frontend/src/utils/linkedInOAuthConnect.ts<br/>onMessage() Listener"]
    E --> F["isTrustedOAuthMessageOrigin() validation"]
    end
```
*Figure 2: Secure postMessage callback architecture bridging backend HTML rendering to frontend message handlers.*

### Key Security Controls:
- **Origin Normalization:** `normalize_origin()` strips trailing slashes and validates HTTP/HTTPS schemes [backend/services/integrations/oauth_callback_utils.py:24-30]().
- **Target Restriction:** `trusted_frontend_origin()` checks `OAUTH_CALLBACK_ALLOWED_ORIGINS` or falls back to `FRONTEND_URL` to populate the exact `target.postMessage` target origin, preventing wildcard data leakage [backend/services/integrations/oauth_callback_utils.py:33-43]().
- **Client-Side Validation:** `isTrustedOAuthMessageOrigin()` in the frontend filters incoming postMessage events against explicit allowlists and local development ngrok heuristics [frontend/src/utils/linkedInOAuthConnect.ts:41-54]().

Sources: `backend/services/integrations/oauth_callback_utils.py:1-87]`, `frontend/src/utils/linkedInOAuthConnect.ts:32-54]()`

---

## 4. Token Monitoring & Background Health Checks
To prevent silent publishing failures caused by expired or revoked OAuth credentials, ALwrity runs automated token monitoring routines.

- **Monitoring Service:** `backend/services/oauth_token_monitoring_service.py` defines per-platform connection checkers (`_check_gsc`, `_check_bing`, `_check_wordpress`, `_check_wix`, `_check_youtube`, `_check_linkedin`) [backend/services/oauth_token_monitoring_service.py:30-101]().
- **Safe Execution Wrapper:** `_safe_check()` wraps each platform probe in a try/catch block, ensuring that an unexpected failure or missing credential in one platform never aborts the detection loop for other connected integrations [backend/services/oauth_token_monitoring_service.py:115-136]().
- **Aggregated Detection:** `get_connected_platforms(user_id)` returns an active list of connected platform identifiers (`gsc`, `bing`, `wordpress`, `wix`, `youtube`, `linkedin`) for dashboard consumption [backend/services/oauth_token_monitoring_service.py:139-169]().
- **Scheduler Executor:** Background execution is triggered via `backend/services/scheduler/executors/oauth_token_monitoring_executor.py`, which periodically evaluates tenant token expiration horizons.

Sources: `backend/services/oauth_token_monitoring_service.py:1-176]`, `backend/services/scheduler/executors/oauth_token_monitoring_executor.py:1-50]()`

---

## 5. Publishing Targets & Adapters
Once authentication tokens are verified and stored, content generated via the Blog Writer, LinkedIn Studio, or Campaign Creator is dispatched to external publishers.

- **Wix Publishing:** `WixService` and `WixBlogService` handle HTML/Markdown conversion to Wix Ricos JSON format (`ricos_builder`), SEO metadata attachment (`build_seo_data`), and draft/published post creation (`publish_blog_post`) [backend/services/wix_service.py:18-25]().
- **WordPress Publishing:** Utilizes WordPress REST endpoints authenticated via stored OAuth bearer tokens to push articles, categories, and featured media.

Sources: `backend/services/wix_service.py:1-166]`, `backend/services/integrations/wix/blog_publisher.py:1-80]()`

---

# Page: Subscription, Usage Tracking & Billing

# Subscription, Usage Tracking & Billing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/README.md](backend/README.md)
- [backend/api/assets_serving.py](backend/api/assets_serving.py)
- [backend/api/subscription/routes/alerts.py](backend/api/subscription/routes/alerts.py)
- [backend/api/subscription/routes/dashboard.py](backend/api/subscription/routes/dashboard.py)
- [backend/api/subscription/routes/plans.py](backend/api/subscription/routes/plans.py)
- [backend/api/subscription/routes/route_access_audit.py](backend/api/subscription/routes/route_access_audit.py)
- [backend/api/subscription/routes/subscriptions.py](backend/api/subscription/routes/subscriptions.py)
- [backend/api/subscription/routes/usage.py](backend/api/subscription/routes/usage.py)
- [backend/docs/backlink_migration_audit.md](backend/docs/backlink_migration_audit.md)
- [backend/models/subscription_models.py](backend/models/subscription_models.py)
- [backend/scripts/debug_specific_user.py](backend/scripts/debug_specific_user.py)
- [backend/scripts/migrate_api_provider_enum.py](backend/scripts/migrate_api_provider_enum.py)
- [backend/scripts/run_subscription_constraints_migration.py](backend/scripts/run_subscription_constraints_migration.py)
- [backend/scripts/smoke_test_podcast_demo.py](backend/scripts/smoke_test_podcast_demo.py)
- [backend/services/subscription/pricing_service.py](backend/services/subscription/pricing_service.py)
- [backend/services/subscription/stripe_service.py](backend/services/subscription/stripe_service.py)
- [backend/services/subscription/usage_tracking_helpers/__init__.py](backend/services/subscription/usage_tracking_helpers/__init__.py)
- [backend/services/subscription/usage_tracking_helpers/usage_reset_helpers.py](backend/services/subscription/usage_tracking_helpers/usage_reset_helpers.py)
- [backend/services/subscription/usage_tracking_helpers/usage_stats_helpers.py](backend/services/subscription/usage_tracking_helpers/usage_stats_helpers.py)
- [backend/services/subscription/usage_tracking_helpers/usage_trends_helpers.py](backend/services/subscription/usage_tracking_helpers/usage_trends_helpers.py)
- [backend/services/subscription/usage_tracking_service.py](backend/services/subscription/usage_tracking_service.py)
- [docs/Billing_Subscription/stripe-dev-guide.md](docs/Billing_Subscription/stripe-dev-guide.md)
- [docs/Billing_Subscription/stripe-go-live-checklist.md](docs/Billing_Subscription/stripe-go-live-checklist.md)
- [frontend/src/components/App/CopilotWrappers.tsx](frontend/src/components/App/CopilotWrappers.tsx)
- [frontend/src/components/App/InitialRouteHandler.tsx](frontend/src/components/App/InitialRouteHandler.tsx)
- [frontend/src/components/App/TokenInstaller.tsx](frontend/src/components/App/TokenInstaller.tsx)
- [frontend/src/components/Landing/LandingFooter.tsx](frontend/src/components/Landing/LandingFooter.tsx)
- [frontend/src/components/Landing/NavAuthButton.tsx](frontend/src/components/Landing/NavAuthButton.tsx)
- [frontend/src/components/Pricing/PricingBillingToggle.tsx](frontend/src/components/Pricing/PricingBillingToggle.tsx)
- [frontend/src/components/Pricing/PricingComparisonGrid.tsx](frontend/src/components/Pricing/PricingComparisonGrid.tsx)
- [frontend/src/components/Pricing/PricingGridPlanHeader.tsx](frontend/src/components/Pricing/PricingGridPlanHeader.tsx)
- [frontend/src/components/Pricing/PricingJsonLd.tsx](frontend/src/components/Pricing/PricingJsonLd.tsx)
- [frontend/src/components/Pricing/PricingPage.tsx](frontend/src/components/Pricing/PricingPage.tsx)
- [frontend/src/components/Pricing/PricingPage/PlanCard.tsx](frontend/src/components/Pricing/PricingPage/PlanCard.tsx)
- [frontend/src/components/billing/CompactBillingDashboard/hooks/useCompactBillingData.ts](frontend/src/components/billing/CompactBillingDashboard/hooks/useCompactBillingData.ts)
- [frontend/src/components/billing/CompactBillingDashboard/index.tsx](frontend/src/components/billing/CompactBillingDashboard/index.tsx)
- [frontend/src/components/billing/EnhancedBillingDashboard.tsx](frontend/src/components/billing/EnhancedBillingDashboard.tsx)
- [frontend/src/components/billing/SubscriptionRenewalHistory.tsx](frontend/src/components/billing/SubscriptionRenewalHistory.tsx)
- [frontend/src/components/shared/UsageDashboard.tsx](frontend/src/components/shared/UsageDashboard.tsx)
- [frontend/src/contexts/SubscriptionContext.tsx](frontend/src/contexts/SubscriptionContext.tsx)
- [frontend/src/hooks/useOAuthTokenAlerts.ts](frontend/src/hooks/useOAuthTokenAlerts.ts)
- [frontend/src/hooks/useSubscriptionGuard.ts](frontend/src/hooks/useSubscriptionGuard.ts)
- [frontend/src/pages/BillingPage.tsx](frontend/src/pages/BillingPage.tsx)
- [frontend/src/services/billingService.ts](frontend/src/services/billingService.ts)
- [frontend/src/types/billing.ts](frontend/src/types/billing.ts)

</details>



## Purpose and Scope
This page documents the technical implementation of ALwrity's subscription management, API usage tracking, cost monitoring, and Stripe billing integration. It details the SQLAlchemy persistence models, backend pricing and usage services, Stripe checkout orchestration, API rate limit enforcement, and frontend state contexts.

---

## Data Models & Database Schema

ALwrity persists subscription states, pricing tiers, and granular API transaction logs using SQLAlchemy models defined in `backend/models/subscription_models.py`.

*   **`SubscriptionTier`**: Enum defining available plan tiers (`free`, `basic`, `pro`, `enterprise`) [backend/models/subscription_models.py]().
*   **`UsageStatus`**: Enum tracking account standing (`active`, `warning`, `limit_reached`, `suspended`, `cancelled`, `past_due`) [backend/models/subscription_models.py]().
*   **`APIProvider`**: Enum encompassing supported LLM, research, media, and search providers (`gemini`, `openai`, `anthropic`, `mistral`, `wavespeed`, `tavily`, `serper`, `exa`, `stability`, `video`, `audio`, etc.) [backend/models/subscription_models.py]().
*   **`SubscriptionPlan`**: Table mapping tiers to monthly/yearly pricing and explicit per-provider call/token limits, alongside cost caps [backend/models/subscription_models.py]().
*   **`UserSubscription`**: Links individual users (`user_id`) to an active `SubscriptionPlan`, tracking billing cycles, period start/end timestamps, and Stripe customer/subscription identifiers [backend/models/subscription_models.py]().
*   **`ProcessedStripeEvent`**: Enforces idempotency for Stripe webhook processing by recording event IDs and handling states [backend/models/subscription_models.py]().
*   **`APIUsageLog`**: Records granular metadata for every API invocation, tracking input/output tokens, provider model strings, and calculated costs [backend/models/subscription_models.py]().

```mermaid
graph TD
  subgraph "Database Models"
    SP[SubscriptionPlan] -->|has many| US[UserSubscription]
    US -->|references| SP
    AL[APIUsageLog] -->|logs usage for| US
    PSE[ProcessedStripeEvent] -->|tracks webhooks| SP
  end
  subgraph "Code Entities"
    M1["backend/models/subscription_models.py:SubscriptionPlan"]
    M2["backend/models/subscription_models.py:UserSubscription"]
    M3["backend/models/subscription_models.py:APIUsageLog"]
    M4["backend/models/subscription_models.py:ProcessedStripeEvent"]
  end
  SP -.-> M1
  US -.-> M2
  AL -.-> M3
  PSE -.-> M4

  classDef default stroke:#333,stroke-width:2px;
```
*Sources: [backend/models/subscription_models.py]()*

---

## Pricing Service & Default Plans

The backend pricing module (`backend/services/subscription/pricing_service.py`) defines default subscription tiers (`DEFAULT_SUBSCRIPTION_PLANS`) with specific limits and cost caps:

*   **Free Tier**: 50 AI text calls, 10 Tavily/Serper searches, 10 Stability images, 2 video renders, $2.00 monthly cost cap [backend/services/subscription/pricing_service.py]().
*   **Basic Tier**: 500 AI text calls, 200 Tavily searches, 25 Stability images, 10 videos, 100 audio clips, $25.00 monthly cost cap [backend/services/subscription/pricing_service.py]().
*   **Pro Tier**: 3,000 AI text calls, 1,000 Tavily searches, 100 images, 30 videos, $100.00 monthly cost cap [backend/services/subscription/pricing_service.py]().
*   **Enterprise Tier**: Unlimited calls across all providers with a $500.00 cost cap [backend/services/subscription/pricing_service.py]().

API endpoints for discovering available plans and provider pricing are exposed through `backend/api/subscription/routes/plans.py`:
*   `GET /plans`: Returns active subscription plans and associated limits [backend/api/subscription/routes/plans.py]().
*   `GET /pricing`: Retrieves provider token/request pricing lists [backend/api/subscription/routes/plans.py]().

```mermaid
graph TD
  Client[ClientBrowser] -->|GET /api/subscription/plans| PlansRoute["backend/api/subscription/routes/plans.py:get_subscription_plans"]
  PlansRoute -->|Queries DB| DB[(Database)]
  DB -->|Returns Plans| PlansRoute
  PlansRoute -->|Falls back if empty| DefPlans["backend/services/subscription/pricing_service.py:DEFAULT_SUBSCRIPTION_PLANS"]
  DefPlans -->|Formatted JSON| Client

  classDef default stroke:#333,stroke-width:2px;
```
*Sources: [backend/services/subscription/pricing_service.py](), [backend/api/subscription/routes/plans.py]()*

---

## Stripe Integration & Checkout

Payment processing is orchestrated via `backend/services/subscription/stripe_service.py`. 

*   **Mode Detection**: `_detect_stripe_mode()` checks `STRIPE_MODE` or inspects prefix strings on `STRIPE_SECRET_KEY` (`sk_live_` vs `sk_test_`) [backend/services/subscription/stripe_service.py]().
*   **Price Mapping**: Loads required tier/cycle mappings (`STRIPE_PLAN_PRICE_MAPPING`) from environment variables [backend/services/subscription/stripe_service.py]().
*   **Customer Management**: `_get_or_create_customer()` queries existing Stripe customer entries or creates new ones tied to the user profile [backend/services/subscription/stripe_service.py]().

```mermaid
graph TD
  Req[CheckoutRequest] --> StripeSvc["backend/services/subscription/stripe_service.py:StripeService"]
  StripeSvc -->|Detects Mode| ModeDet["backend/services/subscription/stripe_service.py:_detect_stripe_mode"]
  StripeSvc -->|Get/Create Customer| Cust["backend/services/subscription/stripe_service.py:_get_or_create_customer"]
  Cust -->|Stripe API SDK| StripeAPI[Stripe API]

  classDef default stroke:#333,stroke-width:2px;
```
*Sources: [backend/services/subscription/stripe_service.py]()*

---

## Usage Tracking & Limit Enforcement

The usage tracking architecture relies on a facade pattern (`backend/services/subscription/usage_tracking_service.py`) delegating specialized aggregation and enforcement tasks to submodules [backend/services/subscription/usage_tracking_service.py]().

*   **`UsageTrackingService`**: Initializes a TTL cache (`_enforce_cache`) to minimize database chatter during API call verification [backend/services/subscription/usage_tracking_service.py]().
*   **Period Resolution**: `_get_authoritative_billing_period_keys()` resolves current active billing intervals from `UserSubscription` records with fallback to calendar periods [backend/services/subscription/usage_tracking_service.py]().
*   **Statistics Aggregation**: Computes provider-specific breakdowns (`provider_breakdown`), token usage totals, and cost percentages [backend/services/subscription/usage_tracking_service.py]().

```mermaid
graph TD
  APIReq[API Request] --> UTS["backend/services/subscription/usage_tracking_service.py:UsageTrackingService"]
  UTS -->|Check Cache| Cache{Cache Hit?}
  Cache -->|Yes| ReturnResult[Return Enforcement Result]
  Cache -->|No| Period["backend/services/subscription/usage_tracking_service.py:_get_authoritative_billing_period_keys"]
  Period --> DBQuery[(Database Summary Query)]
  DBQuery --> Evaluate[Enforce Limits & Check Thresholds]
  Evaluate --> StoreCache[Update TTL Cache]

  classDef default stroke:#333,stroke-width:2px;
```
*Sources: [backend/services/subscription/usage_tracking_service.py]()*

---

## Frontend Subscription Management & Billing UI

Frontend billing management is anchored by React contexts, API routing wrappers, and views:

*   **`SubscriptionContext`**: Manages subscription state polling (`checkSubscription`), throttles requests (5s minimum interval), handles checkout verification, and exposes `useSubscription()` [frontend/src/contexts/SubscriptionContext.tsx]().
*   **`billingService`**: Axios instance configured with request interceptors to inject Clerk authentication tokens and handle error recovery (`billingAPI`) [frontend/src/services/billingService.ts]().
*   **`PricingPage`**: Renders pricing tiers, handles billing mode variations (`alpha`, `demo`, `production`), and manages checkout modals [frontend/src/components/Pricing/PricingPage.tsx]().
*   **`InitialRouteHandler`**: Evaluates subscription status on app boot, routing users to `/pricing`, `/onboarding`, or `/dashboard` based on subscription activity and checkout flags [frontend/src/components/App/InitialRouteHandler.tsx]().

```mermaid
graph TD
  InitRoute["frontend/src/components/App/InitialRouteHandler.tsx:InitialRouteHandler"] -->|Calls| SubCtx["frontend/src/contexts/SubscriptionContext.tsx:checkSubscription"]
  SubCtx -->|HTTP Request| BillSvc["frontend/src/services/billingService.ts:billingAPI"]
  BillSvc -->|GET /api/subscription/status| FastAPI[FastAPI Backend]
  InitRoute -->|Redirect Decision| PricingComp["frontend/src/components/Pricing/PricingPage.tsx:PricingPage"]

  classDef default stroke:#333,stroke-width:2px;
```
*Sources: [frontend/src/contexts/SubscriptionContext.tsx](), [frontend/src/services/billingService.ts](), [frontend/src/components/Pricing/PricingPage.tsx](), [frontend/src/components/App/InitialRouteHandler.tsx]()*

---

# Page: Testing & Quality

# Testing & Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/images.py](backend/api/images.py)
- [backend/api/podcast/handlers/analysis.py](backend/api/podcast/handlers/analysis.py)
- [backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md](backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md)
- [backend/services/blog_writer/seo/blog_content_seo_analyzer.py](backend/services/blog_writer/seo/blog_content_seo_analyzer.py)
- [backend/services/intelligence/agent_context_vfs.py](backend/services/intelligence/agent_context_vfs.py)
- [backend/services/intelligence/agent_flat_context.py](backend/services/intelligence/agent_flat_context.py)
- [backend/services/persona/enhanced_linguistic_analyzer.py](backend/services/persona/enhanced_linguistic_analyzer.py)
- [backend/services/research/trends/google_trends_service.py](backend/services/research/trends/google_trends_service.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/services/test_visual_data_extractor.py](backend/tests/services/test_visual_data_extractor.py)
- [backend/tests/test_agent_context_vfs.py](backend/tests/test_agent_context_vfs.py)
- [backend/tests/test_enterprise_gsc_services.py](backend/tests/test_enterprise_gsc_services.py)
- [backend/tests/test_evidence_accordion_label_logic.py](backend/tests/test_evidence_accordion_label_logic.py)
- [backend/tests/test_oauth_token_monitoring_executor_wix.py](backend/tests/test_oauth_token_monitoring_executor_wix.py)
- [backend/tests/test_phase2_linguistic_analysis.py](backend/tests/test_phase2_linguistic_analysis.py)
- [backend/tests/test_phase3_prompt_tightening.py](backend/tests/test_phase3_prompt_tightening.py)
- [backend/tests/test_seo_dashboard_routes_smoke.py](backend/tests/test_seo_dashboard_routes_smoke.py)
- [backend/tests/test_sif2_issue_fixes.py](backend/tests/test_sif2_issue_fixes.py)
- [backend/tests/test_subscription_provider_detection.py](backend/tests/test_subscription_provider_detection.py)
- [backend/tests/test_wordpress_oauth_content.py](backend/tests/test_wordpress_oauth_content.py)
- [backend/tests/test_wordpress_publisher_dispatch.py](backend/tests/test_wordpress_publisher_dispatch.py)

</details>



## Purpose & Scope

This page provides a high-level overview of ALwrity's testing architecture, quality assurance workflows, pytest suites, fixture management, and maintenance tooling. ALwrity enforces rigorous test coverage across its FastAPI backend services, Semantic Intelligence Framework (SIF) pipelines, and route registration modules to guarantee enterprise reliability.

For detailed technical breakdowns, refer to the child pages:
- [Backend Test Suites & Fixtures](#9.1) — Covers the `tests/` layout, conftest patterns, database isolation, SIF regression tests, and smoke tests.
- [Scripts, Migrations & Maintenance Tooling](#9.2) — Covers `backend/scripts/`, database schema migrations, enum/constraint updates, and CI lint guards.

---

## 1. Test Architecture & Pytest Suites Overview

The backend test suite resides under `backend/tests/` and is powered by `pytest`. Tests are structured to isolate functional components—ranging from subscription provider heuristics [backend/tests/test_subscription_provider_detection.py:1-20]() to enterprise SEO services [backend/tests/test_enterprise_gsc_services.py:25-50]().

```mermaid
graph TD
    A["PytestRunner"] --> B["UnitTests[backend/tests/test_subscription_provider_detection.py]"]
    A --> C["IntegrationTests[backend/tests/test_enterprise_gsc_services.py]"]
    A --> D["SmokeTests[backend/tests/test_seo_dashboard_routes_smoke.py]"]
    A --> E["RegressionTests[backend/tests/test_sif2_issue_fixes.py]"]
    
    B --> F["ProviderDetection[detect_actual_provider]"]
    C --> G["EnterpriseSEO[EnterpriseSEOService]"]
    D --> H["RouteRegistry[fastapi_app.routes]"]
    E --> I["SIFFixes[Issue620Regression]"]

    sub5["Sources: backend/tests/conftest.py, backend/tests/test_subscription_provider_detection.py, backend/tests/test_seo_dashboard_routes_smoke.py, backend/tests/test_sif2_issue_fixes.py"]
    style sub5 fill:none,stroke:none
```
*Diagram 1: Test Suite Architecture mapping test runners to underlying service verification modules.*

Sources: `backend/tests/conftest.py:1-30]`, `backend/tests/test_subscription_provider_detection.py:1-20]`, `backend/tests/test_seo_dashboard_routes_smoke.py:1-40]`, `backend/tests/test_sif2_issue_fixes.py:1-25]()`

---

## 2. Test Fixtures & Environment Isolation (`conftest.py`)

The global test configuration in `backend/tests/conftest.py` sets up environment overrides, dynamic module stubs for optional heavy dependencies (e.g., `spacy`), and SQLite schema generators [backend/tests/conftest.py:1-110](). 

Key responsibilities of the conftest setup include:
- **Syspath Injection:** Inserts `BACKEND_ROOT` into `sys.path` to ensure absolute imports resolve correctly [backend/tests/conftest.py:14-16]().
- **Environment Forcing:** Forces testing configuration variables (e.g., `dotenv.load_dotenv`) [backend/tests/conftest.py:18-25]().
- **In-Memory Schema Bootstrapping:** Initializes lightweight SQLite tables (`wordpress_oauth_tokens`, `wordpress_sites`, etc.) to support database-dependent tests without touching production files [backend/tests/conftest.py:105-199]().

For detailed fixture lifecycles and conftest patterns, see [Backend Test Suites & Fixtures](#9.1).

Sources: `backend/tests/conftest.py:1-199]()`

---

## 3. Regression, Smoke & Quality Guard Tests

ALwrity employs specialized smoke and regression test modules to protect against deployment breakages, missing route bindings, and concurrency regressions:
- **Route Smoke Tests:** `test_seo_dashboard_routes_smoke.py` imports app entrypoints (`backend.app`, `backend.main`) and verifies that required endpoints such as `/api/seo-dashboard/cache-stats` and `/api/seo-dashboard/sif-health` are actively registered [backend/tests/test_seo_dashboard_routes_smoke.py:34-56]().
- **Source-Level Regression Tests:** `test_sif2_issue_fixes.py` inspects source code files directly (e.g., `services/scheduler/executors/sif_indexing_executor.py` and `services/intelligence/agent_flat_context.py`) to assert that specific bug fixes (such as 24-hour retry schedules and `get_workspace_root` delegation) remain intact [backend/tests/test_sif2_issue_fixes.py:1-60]().

```mermaid
graph TD
    A["CIQualityGate"] --> B["SmokeTest[test_seo_dashboard_routes_smoke.py]"]
    A --> C["SourceRegression[test_sif2_issue_fixes.py]"]
    A --> D["ProviderTests[test_subscription_provider_detection.py]"]
    
    B --> E["VerifyFastAPIRoutes[fastapi_app.routes]"]
    C --> F["InspectSourceCode[_read]"]
    D --> G["ParametrizedProviderChecks[detect_actual_provider]"]

    sub6["Sources: backend/tests/test_seo_dashboard_routes_smoke.py, backend/tests/test_sif2_issue_fixes.py, backend/tests/test_subscription_provider_detection.py"]
    style sub6 fill:none,stroke:none
```
*Diagram 2: CI Quality Gate validation flow checking route registration, source integrity, and heuristics.*

Sources: `backend/tests/test_seo_dashboard_routes_smoke.py:1-57]`, `backend/tests/test_sif2_issue_fixes.py:1-60]`, `backend/tests/test_subscription_provider_detection.py:1-25]()`

---

## 4. Maintenance Tooling & Migration Scripts

Maintenance tooling and database schema migration utilities are maintained under `backend/scripts/` and root execution paths. These tools provide automated DB inspection, enum/constraint migrations, and workspace verification.

For detailed documentation on executing maintenance scripts and running CI checks, see [Scripts, Migrations & Maintenance Tooling](#9.2).

Sources: `backend/tests/conftest.py:1-30]()`

---

# Page: Backend Test Suites & Fixtures

# Backend Test Suites & Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/api/images.py](backend/api/images.py)
- [backend/api/podcast/handlers/analysis.py](backend/api/podcast/handlers/analysis.py)
- [backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md](backend/docs/AGENT_FLAT_CONTEXT_REVIEW.md)
- [backend/services/blog_writer/seo/blog_content_seo_analyzer.py](backend/services/blog_writer/seo/blog_content_seo_analyzer.py)
- [backend/services/intelligence/agent_context_vfs.py](backend/services/intelligence/agent_context_vfs.py)
- [backend/services/intelligence/agent_flat_context.py](backend/services/intelligence/agent_flat_context.py)
- [backend/services/intelligence/agents/team_catalog.py](backend/services/intelligence/agents/team_catalog.py)
- [backend/services/persona/enhanced_linguistic_analyzer.py](backend/services/persona/enhanced_linguistic_analyzer.py)
- [backend/services/research/trends/google_trends_service.py](backend/services/research/trends/google_trends_service.py)
- [backend/tests/conftest.py](backend/tests/conftest.py)
- [backend/tests/services/test_visual_data_extractor.py](backend/tests/services/test_visual_data_extractor.py)
- [backend/tests/test_agent_context_vfs.py](backend/tests/test_agent_context_vfs.py)
- [backend/tests/test_enterprise_gsc_services.py](backend/tests/test_enterprise_gsc_services.py)
- [backend/tests/test_evidence_accordion_label_logic.py](backend/tests/test_evidence_accordion_label_logic.py)
- [backend/tests/test_oauth_token_monitoring_executor_wix.py](backend/tests/test_oauth_token_monitoring_executor_wix.py)
- [backend/tests/test_phase2_linguistic_analysis.py](backend/tests/test_phase2_linguistic_analysis.py)
- [backend/tests/test_phase3_prompt_tightening.py](backend/tests/test_phase3_prompt_tightening.py)
- [backend/tests/test_seo_dashboard_routes_smoke.py](backend/tests/test_seo_dashboard_routes_smoke.py)
- [backend/tests/test_sif2_issue_fixes.py](backend/tests/test_sif2_issue_fixes.py)
- [backend/tests/test_sif3_quick_wins.py](backend/tests/test_sif3_quick_wins.py)
- [backend/tests/test_wordpress_oauth_content.py](backend/tests/test_wordpress_oauth_content.py)
- [backend/tests/test_wordpress_publisher_dispatch.py](backend/tests/test_wordpress_publisher_dispatch.py)
- [frontend/src/components/TeamActivity/AgentHelpModal.tsx](frontend/src/components/TeamActivity/AgentHelpModal.tsx)

</details>



The backend test suite of ALwrity resides under the `backend/tests/` directory and utilizes `pytest` as its primary test runner. The suite is structured to validate core APIs, service logic, database initialization, semantic intelligence framework (SIF) components, and application route registration via smoke tests.

---

## 1. Test Suite Layout & Organization

The backend testing architecture is divided into unit tests, integration suites, service-level tests, and source-level AST regression tests. 

* `backend/tests/conftest.py`: Global pytest configuration, environment injection, and schema bootstrap fixtures.
* `backend/tests/test_sif3_quick_wins.py`: Source-level regression checks for SIF agent catalog and quick-win bug fixes.
* `backend/tests/test_sif2_issue_fixes.py`: AST and pattern-based verification tests for SIF background execution and error logging.
* `backend/tests/test_seo_dashboard_routes_smoke.py`: FastAPI route registration smoke tests ensuring endpoints are mounted correctly.
* `backend/tests/test_enterprise_gsc_services.py`: Async integration tests for Enterprise SEO and GSC analytics.

```mermaid
graph TD
    subgraph "Test Execution Engine"
    A["pytest"] --> B["backend/tests/conftest.py"]
    end
    subgraph "Test Categories"
    B --> C["test_sif3_quick_wins.py"]
    B --> D["test_sif2_issue_fixes.py"]
    B --> E["test_seo_dashboard_routes_smoke.py"]
    B --> F["test_enterprise_gsc_services.py"]
    end
    subgraph "Code Entities Under Test"
    C --> G["services/intelligence/agents/team_catalog.py"]
    D --> H["services/scheduler/executors/sif_indexing_executor.py"]
    E --> I["backend.app"]
    F --> J["EnterpriseSEOService"]
    end
```
Sources: [backend/tests/conftest.py:1-12](), [backend/tests/test_sif3_quick_wins.py:1-15](), [backend/tests/test_seo_dashboard_routes_smoke.py:30-40]()

---

## 2. Conftest Patterns & Environment Bootstrapping

The global fixture configuration in `backend/tests/conftest.py` initializes the Python search path, loads local environment files, and establishes in-memory or temporary database tables for testing external platform integrations like WordPress and Wix.

Key bootstrap mechanisms implemented in `backend/tests/conftest.py`:
* **Path Injection**: Inserts `BACKEND_ROOT` into `sys.path` to allow absolute package imports [backend/tests/conftest.py:14-16]().
* **Environment Overrides**: Automatically loads `.env` or injects fallback stubs for missing modules [backend/tests/conftest.py:18-25]().
* **Provider Stubbing**: Mocks image generation providers (`services.llm_providers.main_image_generation`) to return deterministic byte buffers during isolated unit tests [backend/tests/conftest.py:32-103]().
* **SQLite Schema Helpers**: Initializes lightweight mock tables (`wordpress_oauth_tokens`, `wordpress_sites`, `wix_oauth_tokens`, etc.) for database dependency testing [backend/tests/conftest.py:109-200]().

```mermaid
graph TD
    subgraph "Conftest Initialization"
    A["pytest_run"] --> B["backend/tests/conftest.py"]
    B --> C["sys.path.insert(0, BACKEND_ROOT)"]
    B --> D["dotenv.load_dotenv(.env)"]
    B --> E["sys.modules Stubbing"]
    end
    subgraph "Schema Mocking"
    E --> F["_init_wordpress_oauth_tokens"]
    E --> G["_init_wordpress_sites"]
    E --> H["_init_wix_oauth_tokens"]
    end
```
Sources: [backend/tests/conftest.py:1-104]()

---

## 3. SIF and Workflow Regression Tests

To prevent regressions in the Semantic Intelligence Framework (SIF) and autonomous agent workflows, ALwrity implements structural AST tests. These tests inspect source files directly (`team_catalog.py`, `today_workflow_service.py`, `sif_indexing_executor.py`) to verify that safety guards, agent team catalogs, and metadata structures are correctly configured.

For instance, `test_sif3_quick_wins.py` parses `services/intelligence/agents/team_catalog.py` to confirm that the `AGENT_TEAM_CATALOG` contains the `content_guardian` entry with the `Quality Watchdog` role [backend/tests/test_sif3_quick_wins.py:31-74](). Similarly, `test_sif2_issue_fixes.py` inspects `sif_indexing_executor.py` to verify retry schedules and module-level imports [backend/tests/test_sif2_issue_fixes.py:19-36]().

```mermaid
graph TD
    subgraph "AST Inspection Flow"
    A["test_sif3_quick_wins.py"] --> B["ast.parse(team_catalog.py)"]
    B --> C["_get_catalog"]
    C --> D["Verify AGENT_TEAM_CATALOG"]
    D --> E["Assert content_guardian exists"]
    end
    subgraph "Source Verification"
    F["test_sif2_issue_fixes.py"] --> G["_read(sif_indexing_executor.py)"]
    G --> H["Assert timedelta(hours=24) retry"]
    end
```
Sources: [backend/tests/test_sif3_quick_wins.py:31-82](), [backend/tests/test_sif2_issue_fixes.py:19-36]()

---

## 4. Smoke and Service Tests

FastAPI routing registration and enterprise-grade SEO services are covered by smoke tests and asynchronous integration tests.

* **Route Smoke Tests**: `backend/tests/test_seo_dashboard_routes_smoke.py` imports FastAPI entrypoints (`backend.app`, `backend.main`), installs dependency stubs for heavy packages like `spacy`, and asserts that required paths such as `/api/seo-dashboard/cache-stats` and `/api/seo-dashboard/sif-health` are successfully mounted [backend/tests/test_seo_dashboard_routes_smoke.py:21-56]().
* **SEO Service Tests**: `backend/tests/test_enterprise_gsc_services.py` verifies `EnterpriseSEOService` initialization, concurrent component execution, score calculation logic, and audit status determinations [backend/tests/test_enterprise_gsc_services.py:25-172]().

```mermaid
graph TD
    subgraph "Smoke Test Pipeline"
    A["test_seo_dashboard_routes_smoke.py"] --> B["_install_dependency_stubs()"]
    B --> C["importlib.import_module(backend.app)"]
    C --> D["fastapi_app.routes"]
    D --> E["Assert TARGET_PATHS mounted"]
    end
    subgraph "Service Test Suite"
    F["TestEnterpriseSEOService"] --> G["execute_complete_audit"]
    G --> H["_calculate_overall_score"]
    end
```
Sources: [backend/tests/test_seo_dashboard_routes_smoke.py:21-56](), [backend/tests/test_enterprise_gsc_services.py:25-146]()

---

# Page: Scripts, Migrations & Maintenance Tooling

# Scripts, Migrations & Maintenance Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-forced-user-id.yml](.github/workflows/lint-forced-user-id.yml)
- [.gitignore](.gitignore)
- [backend/alwrity_utils/database_setup.py](backend/alwrity_utils/database_setup.py)
- [backend/api/facebook_writer/services/post_service.py](backend/api/facebook_writer/services/post_service.py)
- [backend/api/facebook_writer/services/remaining_services.py](backend/api/facebook_writer/services/remaining_services.py)
- [backend/api/facebook_writer/services/story_service.py](backend/api/facebook_writer/services/story_service.py)
- [backend/check_cols.py](backend/check_cols.py)
- [backend/check_tables.py](backend/check_tables.py)
- [backend/scripts/check_forced_user_id_patterns.py](backend/scripts/check_forced_user_id_patterns.py)
- [backend/scripts/debug_usage_v2.py](backend/scripts/debug_usage_v2.py)
- [backend/scripts/inspect_user_db.py](backend/scripts/inspect_user_db.py)
- [backend/scripts/verify_db_path.py](backend/scripts/verify_db_path.py)
- [backend/services/monitoring_data_service.py](backend/services/monitoring_data_service.py)
- [backend/services/research/deep_crawl_service.py](backend/services/research/deep_crawl_service.py)
- [backend/services/strategy_copilot_service.py](backend/services/strategy_copilot_service.py)
- [backend/sif_release_readiness_checks.py](backend/sif_release_readiness_checks.py)
- [backend/verify_schema.py](backend/verify_schema.py)

</details>



## Purpose and Scope

This page documents the backend maintenance scripts, database setup utilities, schema inspection tools, and CI linting guardrails located in the root and `backend/scripts/` directories of ALwrity. These tools ensure schema consistency across per-user SQLite databases, prevent multi-tenant security regressions by scanning for hardcoded identifiers, and automate release-readiness validations.

---

## 1. Database Setup & Initialization Tooling

ALwrity employs a multi-tenant workspace architecture where database tables are dynamically initialized per user or globally depending on the execution mode [backend/alwrity_utils/database_setup.py:12-32](). The `DatabaseSetup` class handles foundational schema generation for monitoring, subscriptions, personas, onboarding, and daily workflows [backend/alwrity_utils/database_setup.py:12-43]().

### Key Functions and Execution Flow

- `DatabaseSetup.__init__(production_mode)`: Sets the execution context [backend/alwrity_utils/database_setup.py:15-16]().
- `DatabaseSetup.setup_essential_tables()`: Invokes `init_database()` and sequentially triggers table creation across critical operational domains [backend/alwrity_utils/database_setup.py:18-43]().
- Individual domain setup methods (`_create_monitoring_tables`, `_create_subscription_tables`, `_create_persona_tables`, `_create_onboarding_tables`, `_create_daily_workflow_tables`) bind SQLAlchemy metadata (`Base.metadata.create_all(bind=engine)`) to the active database engine [backend/alwrity_utils/database_setup.py:54-132]().
- `DatabaseSetup.verify_tables()`: Inspects the SQLite master catalog via SQLAlchemy's `inspect(engine)` to ensure essential entities (e.g., `api_monitoring_logs`, `user_subscriptions`, `onboarding_sessions`) are present [backend/alwrity_utils/database_setup.py:134-180]().

```mermaid
graph TD
    sub5[""DatabaseSetup.setup_essential_tables""] --> sub6[""init_database()""]
    sub6 --> sub7[""_create_monitoring_tables""]
    sub6 --> sub8[""_create_subscription_tables""]
    sub6 --> sub9[""_create_persona_tables""]
    sub6 --> sub10[""_create_onboarding_tables""]
    sub6 --> sub11[""_create_daily_workflow_tables""]
    sub11 --> sub12[""verify_tables()""]
    sub12 --> sub13[""sqlalchemy.inspect(engine)""]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Database Initialization Flow connecting setup routines to SQLAlchemy engine bindings.*

**Sources:** `backend/alwrity_utils/database_setup.py:12-180`

---

## 2. Schema Inspection & Migration Diagnostics

Because user data is stored in isolated SQLite instances resolved via `get_user_db_path(user_id)`, administrative and diagnostic scripts are provided to inspect columns, verify schema versions, and perform ad-hoc migrations [backend/verify_schema.py:1-31](), [backend/check_cols.py:1-18]().

### Inspection Utilities

- `backend/verify_schema.py`: Connects to a target SQLite workspace, queries `sqlite_master` for tables matching `daily_%`, and inspects column definitions (`PRAGMA table_info`) to verify the existence of mandatory fields such as `generation_mode`, `committee_agent_count`, and `fallback_used` [backend/verify_schema.py:1-31]().
- `backend/check_cols.py`: Targets specific user databases to dump column arrays for `daily_workflow_plans`, preventing runtime `OperationalError` exceptions when executing newer workflow features [backend/check_cols.py:1-18]().

```mermaid
graph TD
    sub14[""verify_schema.py""] --> sub15[""get_user_db_path(USER_ID)""]
    sub15 --> sub16[""sqlite3.connect(db_path)""]
    sub16 --> sub17[""sqlite_master (table check)""]
    sub17 --> sub18[""PRAGMA table_info(daily_workflow_plans)""]
    sub18 --> sub19[""Column Validation (generation_mode, fallback_used)""]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Schema inspection script data flow validating table columns in multi-tenant SQLite stores.*

**Sources:** `backend/verify_schema.py:1-32()`, `backend/check_cols.py:1-19()`

---

## 3. CI Linting & Enforcement Scripts

To maintain multi-tenant safety guarantees, ALwrity includes automated linter scripts that fail pull requests if hardcoded user identifiers or bypass patterns are introduced outside designated test fixtures [backend/scripts/check_forced_user_id_patterns.py:1-70]().

### Enforcement Rules (`check_forced_user_id_patterns.py`)

- **Excluded Paths**: Automatically bypasses `.git`, virtual environments (`.venv`, `venv`), node modules, bytecode caches, and test fixtures (`/tests/`, `/fixtures/`) [backend/scripts/check_forced_user_id_patterns.py:13-24]().
- **Forbidden Rules**:
  1. `user_id = 1` assignments [backend/scripts/check_forced_user_id_patterns.py:27]().
  2. `force user_id` code comments or markers [backend/scripts/check_forced_user_id_patterns.py:28]().
- **CI Workflow Integration**: Executed automatically in GitHub Actions via `.github/workflows/lint-forced-user-id.yml` on every push and pull request to `main` [.github/workflows/lint-forced-user-id.yml:1-23]().

```mermaid
graph TD
    sub20[".github/workflows/lint-forced-user-id.yml"] --> sub21["Checkout & Setup Python"]
    sub21 --> sub22["backend/scripts/check_forced_user_id_patterns.py"]
    sub22 --> sub23["iter_candidate_files()"]
    sub23 --> sub24["is_excluded(path) check"]
    sub24 --> sub25["Regex Rule Scan: user_id = 1 & force user_id"]
    sub25 --> sub26{"Violations Found?"}
    sub26 -- Yes --> sub27["Exit 1: Fail CI Build"]
    sub26 -- No --> sub28["Exit 0: Pass CI Build"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 3: CI linting workflow pipeline enforcing multi-tenant identifier isolation.*

**Sources:** `.github/workflows/lint-forced-user-id.yml:1-24()`, `backend/scripts/check_forced_user_id_patterns.py:1-70()`

---

## 4. Release Readiness & Validation Tooling

Maintenance tooling includes comprehensive unit-test suites that act as release gates, validating agent semantic health, pillar coverage, and feature-flag boundaries before production deployment [backend/sif_release_readiness_checks.py:1-144]().

### Key Test Suites in `SIFReleaseReadinessTests`

- `test_single_strategy_architect_init_block()`: Verifies agent orchestrator instantiation configurations [backend/sif_release_readiness_checks.py:33-35]().
- `test_semantic_health_returns_canonical_metric()`: Validates real-time semantic monitor metric aggregation [backend/sif_release_readiness_checks.py:37-52]().
- `test_verify_originality_uses_real_scores_sif_guardian()`: Asserts that content originality verification properly queries competitor indexes rather than returning mock values [backend/sif_release_readiness_checks.py:53-76]().
- `test_demo_release_flag_guards_sensitive_routers()`: Confirms that `ALWRITY_DEMO_RELEASE` correctly guards restricted routers (e.g., `facebook_writer`, `linkedin`, `persona`) [backend/sif_release_readiness_checks.py:124-131]().

**Sources:** `backend/sif_release_readiness_checks.py:1-145()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alwrity_utils/dependency_manager.py](backend/alwrity_utils/dependency_manager.py)
- [backend/alwrity_utils/production_optimizer.py](backend/alwrity_utils/production_optimizer.py)
- [backend/alwrity_utils/router_manager.py](backend/alwrity_utils/router_manager.py)
- [backend/api/podcast/handlers/research.py](backend/api/podcast/handlers/research.py)
- [backend/api/podcast/handlers/script.py](backend/api/podcast/handlers/script.py)
- [backend/api/podcast/models.py](backend/api/podcast/models.py)
- [backend/api/today_workflow.py](backend/api/today_workflow.py)
- [backend/app.py](backend/app.py)
- [backend/main.py](backend/main.py)
- [backend/models/backlink_outreach_models.py](backend/models/backlink_outreach_models.py)
- [backend/models/daily_workflow_models.py](backend/models/daily_workflow_models.py)
- [backend/routers/backlink_outreach.py](backend/routers/backlink_outreach.py)
- [backend/routers/wordpress.py](backend/routers/wordpress.py)
- [backend/services/backlink_outreach_models.py](backend/services/backlink_outreach_models.py)
- [backend/services/backlink_outreach_reply_monitor.py](backend/services/backlink_outreach_reply_monitor.py)
- [backend/services/backlink_outreach_scraper.py](backend/services/backlink_outreach_scraper.py)
- [backend/services/backlink_outreach_sender.py](backend/services/backlink_outreach_sender.py)
- [backend/services/backlink_outreach_service.py](backend/services/backlink_outreach_service.py)
- [backend/services/backlink_outreach_storage.py](backend/services/backlink_outreach_storage.py)
- [backend/services/integrations/wordpress_service.py](backend/services/integrations/wordpress_service.py)
- [backend/services/intelligence/agents/agent_orchestrator.py](backend/services/intelligence/agents/agent_orchestrator.py)
- [backend/services/intelligence/sif_agents.py](backend/services/intelligence/sif_agents.py)
- [backend/services/intelligence/sif_singleton_cleanup.py](backend/services/intelligence/sif_singleton_cleanup.py)
- [backend/services/intelligence/txtai_service.py](backend/services/intelligence/txtai_service.py)
- [backend/services/llm_providers/huggingface_provider.py](backend/services/llm_providers/huggingface_provider.py)
- [backend/services/llm_providers/huggingface_provider_clean.py](backend/services/llm_providers/huggingface_provider_clean.py)
- [backend/services/llm_providers/main_text_generation.py](backend/services/llm_providers/main_text_generation.py)
- [backend/services/llm_providers/routing_policy.py](backend/services/llm_providers/routing_policy.py)
- [backend/services/llm_providers/tenant_provider_config.py](backend/services/llm_providers/tenant_provider_config.py)
- [backend/services/product_marketing/personalization_service.py](backend/services/product_marketing/personalization_service.py)
- [backend/services/task_memory_service.py](backend/services/task_memory_service.py)
- [backend/services/today_workflow_service.py](backend/services/today_workflow_service.py)
- [backend/start_alwrity_backend.py](backend/start_alwrity_backend.py)
- [backend/test/test_task_memory_service.py](backend/test/test_task_memory_service.py)
- [backend/tests/test_sif3_quick_wins_round2.py](backend/tests/test_sif3_quick_wins_round2.py)
- [backend/tests/test_sif6_today_workflow.py](backend/tests/test_sif6_today_workflow.py)
- [backend/tests/test_sif_singleton_cleanup.py](backend/tests/test_sif_singleton_cleanup.py)
- [backend/tests/test_today_workflow_pillar_coverage.py](backend/tests/test_today_workflow_pillar_coverage.py)
- [backend/utils/logger_utils.py](backend/utils/logger_utils.py)
- [docs/sif3-legacy-framework-audit.md](docs/sif3-legacy-framework-audit.md)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/api/backlinkOutreachApi.ts](frontend/src/api/backlinkOutreachApi.ts)
- [frontend/src/components/BacklinkOutreach/BacklinkOutreachDashboard.tsx](frontend/src/components/BacklinkOutreach/BacklinkOutreachDashboard.tsx)
- [frontend/src/components/MainDashboard/components/WorkflowProgressBar.tsx](frontend/src/components/MainDashboard/components/WorkflowProgressBar.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel.tsx](frontend/src/components/PodcastMaker/AnalysisPanel.tsx)
- [frontend/src/components/PodcastMaker/AnalysisPanel/tabs/EpisodeDetailsTab.tsx](frontend/src/components/PodcastMaker/AnalysisPanel/tabs/EpisodeDetailsTab.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard.tsx](frontend/src/components/PodcastMaker/PodcastDashboard.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/Header.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/Header.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/ResearchSummary.tsx](frontend/src/components/PodcastMaker/PodcastDashboard/ResearchSummary.tsx)
- [frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts](frontend/src/components/PodcastMaker/PodcastDashboard/usePodcastWorkflow.ts)
- [frontend/src/components/PodcastMaker/PodcastDashboard/utils.ts](frontend/src/components/PodcastMaker/PodcastDashboard/utils.ts)
- [frontend/src/components/PodcastMaker/types.ts](frontend/src/components/PodcastMaker/types.ts)
- [frontend/src/components/SEODashboard/BacklinkOutreachModuleList.tsx](frontend/src/components/SEODashboard/BacklinkOutreachModuleList.tsx)
- [frontend/src/components/shared/FeatureRoute.tsx](frontend/src/components/shared/FeatureRoute.tsx)
- [frontend/src/components/shared/ProtectedRoute.tsx](frontend/src/components/shared/ProtectedRoute.tsx)
- [frontend/src/hooks/usePodcastProjectState.ts](frontend/src/hooks/usePodcastProjectState.ts)
- [frontend/src/services/TaskWorkflowOrchestrator.ts](frontend/src/services/TaskWorkflowOrchestrator.ts)
- [frontend/src/services/contentPlanningOrchestrator.ts](frontend/src/services/contentPlanningOrchestrator.ts)
- [frontend/src/services/podcastApi.ts](frontend/src/services/podcastApi.ts)
- [frontend/src/stores/backlinkOutreachStore.ts](frontend/src/stores/backlinkOutreachStore.ts)
- [frontend/src/stores/workflowStore.ts](frontend/src/stores/workflowStore.ts)
- [frontend/src/types/workflow.ts](frontend/src/types/workflow.ts)
- [frontend/src/utils/demoMode.ts](frontend/src/utils/demoMode.ts)

</details>



## Overview and Scope

This wiki page defines ALwrity-specific architecture concepts, semantic intelligence constructs, workflow metadata models, and integration terms. Each term provides its conceptual definition alongside precise backend and frontend code pointers to help developers navigate the monorepo.

---

## 1. Core Architecture & Runtime Terms

### Feature-Only Mode (Lean Mode vs. Full Mode)
A memory-optimization runtime toggle controlled by the `ALWRITY_ENABLED_FEATURES` environment variable [backend/app.py:38-56](). When configured with a comma-separated list of specific feature names (e.g., `podcast`), ALwrity runs in a lean feature-only mode, bypassing heavy local LLM model bootstrapping [backend/start_alwrity_backend.py:77-90]() and unneeded routers [backend/alwrity_utils/router_manager.py:15-74](), setting logging levels to `WARNING` to suppress debug chatter [backend/app.py:30-34]().

### RouterManager
A modular FastAPI route inclusion utility defined in `backend/alwrity_utils/router_manager.py` [backend/alwrity_utils/router_manager.py:1-4](). It manages core and optional feature registries (`CORE_ROUTER_REGISTRY` and `OPTIONAL_ROUTER_REGISTRY`), dynamically mounting routers based on active feature flags and tenant service configurations [backend/alwrity_utils/router_manager.py:15-74]().

### Idempotency Key
A unique key mechanism ensuring that repeating requests (such as daily workflow generation or background publishing tasks) do not duplicate database entities or trigger redundant external API charges.

```mermaid
graph TD
    A["User Request"] --> B["RouterManager"]
    B --> C["app.py"]
    C --> D["get_enabled_features"]
    D --> E["_is_full_mode"]
    
    subclass["Code Entities"]
    style A stroke:#333
```
*Figure 1: Runtime Configuration Mapping from Environment to Code Entities.*

Sources: `backend/app.py:38-56`, `backend/start_alwrity_backend.py:77-90`, `backend/alwrity_utils/router_manager.py:15-74`

---

## 2. Intelligence & Framework Terms

### SIF (Semantic Intelligence Framework)
The underlying semantic search, clustering, and caching layer built on top of `txtai` [backend/services/intelligence/txtai_service.py:1-6](). It is encapsulated by the `TxtaiIntelligenceService` singleton class [backend/services/intelligence/txtai_service.py:29-85](), providing per-user embedding indices (`workspace/workspace_{user_id}/indices/txtai`), vector similarity search, and automated background indexing [backend/api/today_workflow.py:53-82]().

### Provenance
The lineage metadata tracking how content or daily workflow plans were generated [backend/api/today_workflow.py:138-149](). Provenance attributes record generation modes, committee agent counts, task source breakdowns, and fallback flag states to ensure auditability [backend/api/today_workflow.py:138-149]().

### Rubric
A structured evaluation standard or validation scoring framework applied by LLM validators and background audit agents to measure profile optimization [frontend/src/App.tsx:47](), content compliance, and SEO quality.

```mermaid
graph TD
    A["Semantic Layer SIF"] --> B["TxtaiIntelligenceService"]
    B --> C["workspace_user_id_indices_txtai"]
    B --> D["_run_blocking"]
    
    subclass["Code Entities"]
    style A stroke:#333
```
*Figure 2: Semantic Intelligence Space mapped to TxtaiIntelligenceService Code Entities.*

Sources: `backend/services/intelligence/txtai_service.py:29-85`, `backend/api/today_workflow.py:53-82`, `backend/api/today_workflow.py:138-149`

---

## 3. Workflow & Lifecycle Terms

### Lifecycle Pillars
The six foundational pillars organizing daily digital marketing operations: `plan`, `generate`, `publish`, `analyze`, `engage`, and `remarket` [backend/services/today_workflow_service.py:19-41](). Pillar configurations can be overridden via the `ALWRITY_PILLAR_IDS` environment variable and map content calendar items to specific studio actions [backend/services/today_workflow_service.py:23-41]().

### Podcast Bible
A comprehensive contextual metadata structure and JSON store in the Podcast Studio that governs podcast episodes, character profiles, vocal styles, prompt instructions, and step-by-step cost estimates [frontend/src/components/PodcastMaker/PodcastDashboard.tsx:51]().

### Knobs
User-adjustable generation parameters (such as tone, creativity levels, and preferred model weights) exposed across studio dashboards (e.g., `PodcastDashboard` [frontend/src/components/PodcastMaker/PodcastDashboard.tsx:46]()) to fine-tune AI outputs.

Sources: `backend/services/today_workflow_service.py:19-41`, `frontend/src/components/PodcastMaker/PodcastDashboard.tsx:46-51`

---

## 4. Integration & External Platform Terms

### Unipile
An external integration provider and client wrapper used for cross-platform social media interaction, publishing, and real-time post analytics (particularly for LinkedIn network automation and webhook handlers) [backend/alwrity_utils/router_manager.py:30-36]().

Sources: `backend/alwrity_utils/router_manager.py:30-36`