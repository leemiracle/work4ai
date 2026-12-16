# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitignore
- README.md
- README_EN.md
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx)
- ai-fusion-video-web/package.json
- ai-fusion-video/pom.xml
- ai-fusion-video/src/main/java/com/stonewu/fusion/FusionVideoApplication.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializer.java
- ai-fusion-video/src/main/resources/application.yaml
- ai-fusion-video/src/test/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializerTests.java
- docker-compose.build.yml
- docker-compose.yml

</details>



融光 (AI Fusion Video) is an AI-driven video creation platform designed for content creators [README.md:1-12](). It streamlines the video production lifecycle by automating the transition from written scripts to visual storyboards and final media assets using multi-agent orchestration and various AI generation engines [README.md:61-68]().

### Core Value Proposition

The platform addresses the "blank canvas" problem and the manual overhead of traditional video production through:
*   **Structured Script Management**: Organizing content into episodes and scenes [README.md:71-76]().
*   **Automated Storyboarding**: Using AI to decompose scripts into visual descriptions and camera language [README.md:77-78]().
*   **Multi-Model Generation**: Integration with industry-standard and local models for image and video synthesis [README.md:81-82]().
*   **Agentic Workflow**: A specialized pipeline that handles complex tasks using ReAct-based agents [README.md:80-80]().

Sources: `README.md:1-12`, `README.md:61-82`

---

### Overall Architecture & Technology Stack

融光 utilizes a decoupled architecture featuring a Java 21 / Spring Boot 3.5 backend (`ai-fusion-video`) and a Next.js 16 / React 19 frontend (`ai-fusion-video-web`), backed by MySQL, Redis, and Nginx [README.md:114-123]().

#### System Component Architecture
The following diagram maps functional subsystems to their concrete code entities within the monorepo.

```mermaid
graph TD
    subgraph "Frontend Space [ai-fusion-video-web]"
        UI["app/(dashboard)"] --> Client["lib/api/project.ts"]
        Store["lib/store/"] --> UI
    end

    subgraph "Backend Space [ai-fusion-video]"
        API["ProjectController.java"] --> Service["ProjectService.java"]
        Service --> DB[("MySQL afv_* / MyBatis-Plus")]
        Service --> Agent["AgentScope v2 / FusionVideoApplication.java"]
    end

    Client -- "HTTP/REST & SSE" --> API
```
Sources: `ai-fusion-video/pom.xml:71-90`, `ai-fusion-video-web/package.json:21-50`, `ai-fusion-video/src/main/java/com/stonewu/fusion/FusionVideoApplication.java:13-21`

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Java 21, Spring Boot 3.5, Spring AI, MyBatis Plus, Flyway, AgentScope [ai-fusion-video/pom.xml:39-129]() |
| **Frontend** | Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS v4, Zustand, Shadcn UI [ai-fusion-video-web/package.json:21-45]() |
| **Infrastructure** | MySQL 8, Redis, Docker, Nginx, S3-Compatible Storage [README.md:114-123]() |

Sources: `ai-fusion-video/pom.xml:39-129`, `ai-fusion-video-web/package.json:21-45`, `README.md:114-123`

---

### Core Domain Entities

The system bridges natural language creative intent into persistent data and code entities through the following primary model relationships:

```mermaid
classDiagram
    class Project {
        Long id
        String name
    }
    class Script {
        Long projectId
        Integer episodeNum
    }
    class Storyboard {
        Long scriptId
        String prompt
    }
    class Asset {
        String fileUrl
        String type
    }
    class ApiConfig {
        String platform
        String apiKey
    }

    Project "1" *-- "many" Script
    Script "1" *-- "many" Storyboard
    Storyboard "1" -- "many" Asset : Generates
    ApiConfig "1" -- "many" Storyboard : Powers Generation
```
Sources: `ai-fusion-video/pom.xml:60-120`, `README.md:61-82`

---

### Major Sections & Child Pages

To explore specific modules and components of the platform in depth, consult the child pages and sections below:

*   **[Getting Started](#1.1)** — Running locally via Docker Compose one-click deployment or source development mode, `.env` configuration, middleware services, and the first-time system initialization wizard [README.md:124-231]().
*   **[Project Structure](#1.2)** — Monorepo layout detailing `ai-fusion-video`, `ai-fusion-video-web`, Maven/pnpm setup, contributor conventions, and the development workflow [README.md:114-194]().
*   **Backend Architecture** — Spring Boot configuration beans, global exception handling, and subsystem components [ai-fusion-video/src/main/resources/application.yaml:1-62]().
*   **Core Domain: Projects, Scripts & Storyboards** — End-to-end management of projects, episodic scripts, and visual storyboards [README.md:67-83]().
*   **Frontend Application** — Next.js App Router layout, Zustand global stores, and the AI Pipeline UI [ai-fusion-video-web/package.json:14-51]().
*   **Deployment & Infrastructure** — Multi-stage Dockerfiles, Docker Compose variants, and Nginx reverse proxy routing [docker-compose.build.yml:1-111]().

Sources: `README.md:67-231`, `docker-compose.build.yml:1-112`, `ai-fusion-video/src/main/resources/application.yaml:1-62`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitignore
- README.md
- README_EN.md
- ai-fusion-video-web/app/(auth)/register/page.tsx/register/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx/settings/users/page.tsx)
- ai-fusion-video-web/components/dashboard/sidebar-nav.tsx
- ai-fusion-video-web/lib/api/auth.ts
- ai-fusion-video-web/lib/api/system-init.ts
- ai-fusion-video-web/lib/api/types.ts
- ai-fusion-video-web/lib/api/user.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeConfiguration.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemConfigController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactory.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java
- ai-fusion-video/src/main/resources/application-docker.yaml
- ai-fusion-video/src/main/resources/application-local.yaml
- ai-fusion-video/src/main/resources/application.yaml
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactoryTests.java
- docker-compose.build.yml
- docker-compose.yml

</details>



This page provides a comprehensive technical guide for setting up and running the **融光 (AI Fusion Video)** codebase in a local or production environment. It covers deployment via Docker Compose, source code development mode, `.env` configuration properties, middleware orchestration, and the first-time system initialization wizard.

---

## Environment Prerequisites

Running the platform locally or building from source requires the following toolchain and infrastructure components:

| Component | Requirement | Code / Config Reference |
| :--- | :--- | :--- |
| **Java JDK** | Version 21 (Temurin recommended) | `ai-fusion-video/src/main/resources/application.yaml:1-3()` |
| **Node.js & pnpm** | Node.js 20+ and pnpm 10 | `README.md:190-190()` |
| **Docker Engine** | Docker Desktop or Engine with Compose | `docker-compose.yml:1-47()` |
| **MySQL** | MySQL 8.0+ | `docker-compose.yml:10-31()` |
| **Redis** | Redis 7+ or 8.6+ | `docker-compose.yml:32-47()` |

**Sources:** [README.md:185-193](), [docker-compose.yml:10-47](), [ai-fusion-video/src/main/resources/application.yaml:1-3]()

---

## Configuration and Environment Variables (`.env`)

The runtime environment is configured centrally via environment variables read by Docker Compose or Spring Boot profiles. The root directory provides `.env.example` as a baseline template [.env.example:1-7]().

### Key `.env` Properties

*   **`MYSQL_ROOT_PASSWORD`**: Root password for MySQL 8.0 (`default: 123456`) [.env.example:10-11]().
*   **`REDIS_PASSWORD`**: Authentication password for Redis (`default: 123456`) [.env.example:12-13]().
*   **`APP_PORT`**: External port mapped by Nginx for the unified entrypoint (`default: 8080`) [.env.example:17-20]().
*   **`PUBLIC_API_URL`**: Public root URL for separated frontend/backend deployments [.env.example:28-29]().
*   **`CORS_ALLOWED_ORIGIN_PATTERNS`**: Allowed cross-origin patterns for API requests (`default: *`) [.env.example:30-31](), [ai-fusion-video/src/main/resources/application.yaml:55-57]().
*   **`APP_TIME_ZONE`**: Application IANA zone identifier (`default: Asia/Shanghai`) [.env.example:34-35](), [ai-fusion-video/src/main/resources/application.yaml:50-52]().

**Sources:** [.env.example:1-46](), [ai-fusion-video/src/main/resources/application.yaml:50-57]()

---

## One-Click Deployment (Docker Compose)

Docker Compose provides rapid container orchestration for the entire stack, including MySQL, Redis, Spring Boot backend, Next.js frontend, and Nginx reverse proxy.

### Deployment Workflow

1. Copy the environment template:
   ```bash
   cp .env.example .env
   ```
2. Adjust credentials and ports in `.env` [.env.example:1-46]().
3. Launch pre-built images or build locally:
   - **Using pre-built images**: `docker compose up -d` [docker-compose.yml:1-5]().
   - **Building from source**: `docker compose -f docker-compose.build.yml up -d --build` [docker-compose.build.yml:1-6]().

### Service Architecture and Container Network Topology

The following diagram illustrates container interactions and the reverse proxy entry point routing requests to frontend and backend services.

**Title: Docker Container Network Topology**
```mermaid
graph TD
    subgraph "Public Network"
        "UserBrowser"["User Browser"]
    end

    subgraph "Docker Compose Network"
        "fusion-nginx"["fusion-nginx (nginx:alpine)"]
        "fusion-frontend"["fusion-frontend (Next.js)"]
        "fusion-backend"["fusion-backend (Spring Boot 3.5)"]
        "fusion-mysql"["fusion-mysql (MySQL 8.0)"]
        "fusion-redis"["fusion-redis (Redis 7/8.6)"]

        "fusion-nginx" -- "Proxy /" --> "fusion-frontend"
        "fusion-nginx" -- "Proxy /api & /media" --> "fusion-backend"
        "fusion-backend" -- "JDBC 3306" --> "fusion-mysql"
        "fusion-backend" -- "Lettuce 6379" --> "fusion-redis"
        "fusion-backend" -- "Volume /app/data/media" --> "media_data"["media_data volume"]
    end

    UserBrowser -- "Port APP_PORT (8080)" --> "fusion-nginx"
```

**Sources:** [docker-compose.yml:8-105](), [docker-compose.build.yml:8-106](), [ai-fusion-video/src/main/resources/application.yaml:58-62]()

---

## Source Code Development Mode & Middleware Compose

For local development where Java and Node processes run on the host machine, infrastructure dependencies (MySQL and Redis) can be brought up via middleware compose files, while applications execute in development mode.

### 1. Middleware & Backend Setup
Start MySQL and Redis containers:
```bash
docker compose -f docker-compose-middleware.yml up -d
```
The backend uses the `local` Spring profile configured in `ai-fusion-video/src/main/resources/application-local.yaml` [ai-fusion-video/src/main/resources/application.yaml:18-20](), [ai-fusion-video/src/main/resources/application-local.yaml:1-24]().

Run the Spring Boot application using Maven wrapper:
```bash
./mvnw spring-boot:run
```
Flyway automatically executes database migrations upon startup against the datasource configured at `localhost:43306` [ai-fusion-video/src/main/resources/application.yaml:21-26](), [ai-fusion-video/src/main/resources/application-local.yaml:1-14]().

### 2. Frontend Development Setup
Navigate to the web monorepo directory, install dependencies, and run the development server:
```bash
cd ai-fusion-video-web
pnpm install
pnpm dev
```
The Next.js development server proxies `/api/**` and `/media/**` requests to the local Spring Boot backend running on port `18080` [README.md:207-221]().

**Sources:** [README.md:185-231](), [ai-fusion-video/src/main/resources/application.yaml:1-26](), [ai-fusion-video/src/main/resources/application-local.yaml:1-24]()

---

## First-Time System Initialization Wizard

Upon a clean installation with an empty database, the system detects an uninitialized state and presents a setup wizard to provision the initial super administrator account and default team.

### Initialization Sequence and Data Flow

The initialization protocol is orchestrated by `SystemInitController` on the backend and consumed by `ai-fusion-video-web/lib/api/system-init.ts` on the frontend.

**Title: System Initialization Sequence**
```mermaid
sequenceDiagram
    participant FE as "ai-fusion-video-web (Frontend)"
    participant SIC as "SystemInitController"
    participant US as "UserService"
    participant TS as "TeamService"
    participant DB as "MySQL (afv_user / afv_team)"

    FE->>SIC: "GET /api/system/init/status"
    SIC->>US: "isInitialized()"
    US-->>SIC: "false (0 rows in afv_user)"
    SIC-->>FE: "{ initialized: false }"

    Note over FE: "Render SetupAdmin Wizard UI"

    FE->>SIC: "POST /api/system/init/setup (SetupReqVO)"
    SIC->>US: "initializeAdmin(username, password, nickname)"
    US->>DB: "INSERT INTO afv_user (Admin Role)"
    SIC->>TS: "createInitialTeam(name, ownerUserId)"
    TS->>DB: "INSERT INTO afv_team & afv_team_member"
    SIC->>TS: "getCurrentTeamIdByUser(userId)"
    SIC-->>FE: "LoginRespVO (JWT Access & Refresh Tokens)"
```

### Key Initialization Components

*   **`SystemInitController.getInitStatus()`**: Queries user repository state via `userService.isInitialized()` to check if any admin accounts exist.
*   **`SystemInitController.setup()`**: Accepts `SetupReqVO` payloads, provisions the superuser, and initializes tenant context.
*   **`TeamService.createInitialTeam()`**: Automatically sets up the initial collaboration team, binding the newly created superuser as the `OWNER` under `OwnerScope` multi-tenancy rules.
*   **`LoginRespVO`**: Returns valid JWT tokens immediately following setup to authenticate the administrator session.

**Sources:** [ai-fusion-video/src/main/resources/application.yaml:1-62](), [README.md:67-70]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/api-config-dialog.tsx/settings/ai-models/_components/api-config-dialog.tsx)
- ai-fusion-video-web/package.json
- ai-fusion-video-web/public/brand/fusion-assistant.svg
- ai-fusion-video/pom.xml
- ai-fusion-video/src/main/java/com/stonewu/fusion/FusionVideoApplication.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializer.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializerTests.java
- tools/generate_rongguang_logo_svg.py

</details>



## Purpose and Scope
This page details the monorepo layout, build configuration, contributor conventions, and documentation workflow for the AI Fusion Video (融光) platform. It covers the division between the Spring Boot Java backend (`ai-fusion-video/`) and the Next.js frontend (`ai-fusion-video-web/`), along with auxiliary infrastructure, tooling scripts, and agent governance rules.

---

## Monorepo Layout

The repository follows a decoupled monorepo architecture combining a Maven-managed Java backend and a pnpm-managed Next.js frontend, supported by centralized tooling and container configurations.

| Directory / File | Description |
| :--- | :--- |
| `ai-fusion-video/` | Java backend source code (Spring Boot 3.5, Java 21) [ai-fusion-video/pom.xml:1-39](). |
| `ai-fusion-video-web/` | Frontend source code (Next.js 16, React 19) [ai-fusion-video-web/package.json:1-43](). |
| `docker/` | Configuration files for containerized deployment (Nginx, Docker Compose). |
| `dev-docs/` | Structured workflow documentation (`1-todo/`, `2-in-progress/`, `3-completed/`). |
| `tools/` | Deterministic asset generation and utility scripts (e.g., logo SVG generator) [tools/generate_rongguang_logo_svg.py:1-30](). |
| `AGENTS.md` | Global contributor conventions, styling rules, and code organization policies [AGENTS.md:1-110](). |
| `.github/` | CI/CD pipelines and issue templates. |

**Diagram: System Component Bridge (Natural Language to Code Entity)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI["WebUI"]
        Backend["BackendApplication"]
        TimeZone["TimeZoneInitializer"]
    end

    subgraph "CodeEntitySpace"
        NextApp["ai-fusion-video-web (Next.js 16)"]
        SpringApp["com.stonewu.fusion.FusionVideoApplication"]
        Init["com.stonewu.fusion.config.ApplicationTimeZoneInitializer"]
    end

    UI --> NextApp
    Backend --> SpringApp
    TimeZone --> Init
```
Sources: [ai-fusion-video/pom.xml:1-39](), [ai-fusion-video-web/package.json:1-43](), [tools/generate_rongguang_logo_svg.py:1-30](), [AGENTS.md:1-110]()

---

## Build Systems & Workspace Setup

### Backend: Maven (`ai-fusion-video/`)
The backend relies on Apache Maven with `spring-boot-starter-parent` (version `3.5.14`) targeting Java `21` [ai-fusion-video/pom.xml:6-39](). 
* Application startup is managed by `FusionVideoApplication`, which initializes the Spring context and applies timezone rules [ai-fusion-video/src/main/java/com/stonewu/fusion/FusionVideoApplication.java:15-21]().
* `ApplicationTimeZoneInitializer` intercepts bean initialization to enforce `app.time-zone` configurations globally [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializer.java:11-27]().

### Frontend: pnpm Workspaces (`ai-fusion-video-web/`)
The frontend is built using Next.js `16.1.6` and React `19.2.3`, managed via `pnpm` (version `10.32.1`) [ai-fusion-video-web/package.json:13-43]().
* Relies on `@ant-design/x`, `zustand`, and Tailwind CSS v4 [ai-fusion-video-web/package.json:22-51]().
* Deterministic asset generation tools, such as `tools/generate_rongguang_logo_svg.py`, output vector branding directly into public folders [tools/generate_rongguang_logo_svg.py:22-29]().

Sources: [ai-fusion-video/pom.xml:6-39](), [ai-fusion-video-web/package.json:13-51](), [ai-fusion-video/src/main/java/com/stonewu/fusion/FusionVideoApplication.java:15-21](), [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializer.java:11-27](), [tools/generate_rongguang_logo_svg.py:1-30]()

---

## Contributor Conventions (`AGENTS.md`)

Global collaboration rules and technical constraints are codified in `AGENTS.md` to ensure structural uniformity across modules:
* **Code Organization:** Frontend components must adhere to line limits (pages under 500 lines, components under 400 lines) and use dedicated `_components/` directories for route-specific elements [AGENTS.md:9-13]().
* **Design System:** Shadcn UI components must be installed via `pnpm dlx shadcn@latest add <component> --yes` rather than `npx`, and `components/ui/` source code must remain unmodified [AGENTS.md:15-24]().
* **Backend Constraints:** Direct usage of fully qualified class names is prohibited; all symbols must be explicitly imported [AGENTS.md:91-93](). Caching must be explicitly managed on services using `@Cacheable` and `@CacheEvict`, and user context must be retrieved via `SecurityUtils.requireCurrentUserId()` [AGENTS.md:94-96]().

Sources: [AGENTS.md:1-110]()

---

## Documentation Workflow (`dev-docs/`)

The repository uses a strict state-machine workflow for tracking development tasks and architectural changes under the `dev-docs/` root directory.

| Directory | State | Description |
| :--- | :--- | :--- |
| `dev-docs/1-todo/` | Backlog | Unscheduled tasks named following the `YYYY-MM-DD-待办事项.md` format [AGENTS.md:99-100](). |
| `dev-docs/2-in-progress/` | Active | Active worktrees named `YYYYMMDD-需求名/`, containing `development-plan.md`, `progress-tracking.md`, and `technical-debt.md` [AGENTS.md:101](). |
| `dev-docs/3-completed/` | Archive | Finished feature directories containing a comprehensive `completion-summary.md` [AGENTS.md:102](). |

**Diagram: Documentation Lifecycle Workflow**
```mermaid
graph LR
    Todo["dev-docs/1-todo"] -->| "Start Development" | InProgress["dev-docs/2-in-progress"]
    InProgress -->| "Complete & Summarize" | Completed["dev-docs/3-completed"]
    
    subgraph "Active Worktree Files"
        Plan["development-plan.md"]
        Track["progress-tracking.md"]
        Debt["technical-debt.md"]
    end
    
    InProgress --- Plan
    InProgress --- Track
    InProgress --- Debt
```
Sources: [AGENTS.md:97-103]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx)
- ai-fusion-video-web/package.json
- ai-fusion-video/pom.xml
- ai-fusion-video/src/main/java/com/stonewu/fusion/FusionVideoApplication.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializer.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AsyncConfig.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/PipelineRunStatusRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/RunningPipelineRunRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/storyboard/StoryboardEpisode.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/PipelineCursorParser.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/RunCursor.java
- ai-fusion-video/src/main/resources/db/migration/V1.0.5.0.2__add_episode_compose_video.sql
- ai-fusion-video/src/test/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializerTests.java

</details>



The backend of **AI Fusion Video** is built on **Spring Boot 3.5** and **Java 21**, operating as an AI-orchestrated server that manages multi-agent workflows, media generation pipelines, and secure multi-tenant data access [ai-fusion-video/pom.xml:9-39]().

---

### Package Layout & Request Lifecycle

The codebase is organized by functional domain and infrastructure concerns. The standard request lifecycle flows from REST controllers through service layers, integrating with the AgentScope ecosystem and asynchronous queues.

#### High-Level Package Structure
*   `com.stonewu.fusion.controller`: REST endpoints, pipeline controllers, and assistant APIs.
*   `com.stonewu.fusion.service`: Business logic orchestration, AI services, and durable run management.
*   `com.stonewu.fusion.config`: Spring configuration beans (Time Zone, Async, Security, WebMvc).
*   `com.stonewu.fusion.common`: Cross-cutting concerns such as `GlobalExceptionHandler` and `BusinessException`.
*   `com.stonewu.fusion.entity`: MyBatis-Plus POJOs and relational domain models.

#### Request Flow Diagram
The following diagram bridges the **Natural Language Space** (User Actions) to the **Code Entity Space** (Spring Boot Components).

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User browser request"]
    end

    subgraph "Code Entity Space"
        Filter["TokenAuthenticationFilter"]
        Controller["AiPipelineController / ProjectController"]
        Service["ProjectService / PipelineCursorParser"]
        GlobalHandler["GlobalExceptionHandler"]
    end

    subgraph "Infrastructure Space"
        DB[("MySQL afv_*")]
        RedisStream["Redis Streams"]
    end

    User -->|"HTTP Request + JWT"| Filter
    Filter -->|"SecurityContext"| Controller
    Controller --> Service
    Service -->|"JPA / MyBatis"| DB
    Service -->|"Async Event / SSE"| RedisStream
    Controller -.->|"Exception"| GlobalHandler
```
**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:20-91](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/PipelineCursorParser.java:8-40]()

---

### Configuration Beans & Bootstrapping

The application initializes core runtime properties prior to context loading:
*   **Time Zone Initialization**: `ApplicationTimeZoneInitializer` reads the `app.time-zone` property and configures the default system `TimeZone` and `ZoneId` before Spring beans are instantiated [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializer.java:10-28]().
*   **Asynchronous Processing**: `AsyncConfig` enables Spring's `@Async` capabilities and defines virtual-thread-backed executors such as `videoComposeExecutor` (utilizing JDK 21 virtual threads with concurrency limits for FFmpeg tasks) and `mvcAsyncExecutor` for reactive dispatch [ai-fusion-video/src/main/java/com/stonewu/fusion/config/AsyncConfig.java:13-77]().

**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializer.java:10-28](), [ai-fusion-video/src/main/java/com/stonewu/fusion/config/AsyncConfig.java:13-77]()

---

### Global Exception Handling

Centralized error handling is implemented via `GlobalExceptionHandler`, translating domain exceptions into standard HTTP responses:
*   `BusinessException`: Mapped dynamically based on error codes to appropriate HTTP statuses [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:23-32]().
*   **Validation Errors**: `MethodArgumentNotValidException` and `BindException` return `400 Bad Request` with constraint messages [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:34-46]().
*   **Security Exceptions**: `BadCredentialsException` and `AccessDeniedException` translate to `401 Unauthorized` and `403 Forbidden` respectively [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:48-58]().
*   **SSE / IO Exceptions**: Client disconnections (such as broken pipes or connection resets during SSE streaming) are safely caught and downgraded to debug logs [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:67-83]().

**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:20-91]()

---

### Core Subsystems

The backend functionality is organized into specialized subsystems. For detailed architectural documentation, refer to the corresponding child pages:

*   **Security & Authentication**: JWT dual-token strategy, `TokenService`, `SecurityConfig`, CORS properties, and `OwnerScope` multi-tenancy. For details, see [Security & Authentication](#2.1).
*   **AI Provider Layer**: `AbstractAiProvider` abstraction, concrete provider integrations (OpenAI, DashScope, Anthropic, Gemini, Ollama, GoogleFlow), proxy support, and capability models. For details, see [AI Provider Layer](#2.2).
*   **AgentScope Multi-Agent System**: AgentScope v2 runtime, kernel harness, durable execution runs/events, tools, prompts, skills, and SSE pipeline APIs. For details, see [AgentScope Multi-Agent System](#2.3).
*   **Media Generation Pipeline**: Redis-queue-based image and video task processing, strategy dispatch, async polling, and FFmpeg video composition. For details, see [Media Generation Pipeline](#2.4).
*   **Storage Layer**: `MediaStorageService` facade, `StorageStrategy` interface (Local and S3 backends), and media URL resolution. For details, see [Storage Layer](#2.5).
*   **Database Schema & Migrations**: MySQL `afv_*` relational schema, Flyway migration history, and MyBatis-Plus configuration. For details, see [Database Schema & Migrations](#2.6).
*   **Backend Testing & Build Contracts**: Unit and integration test strategies (`*IT` classes, testcontainers), API dependency contracts, and Jackson compatibility checks. For details, see [Backend Testing & Build Contracts](#2.7).

**Sources:** [ai-fusion-video/pom.xml:9-204](), [ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java:20-91]()

---

# Page: Security & Authentication

# Security & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/README.md
- ai-fusion-video-web/app/(auth)/forgot-password/page.tsx/forgot-password/page.tsx)
- ai-fusion-video-web/app/(auth)/login/page.tsx/login/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/general/page.tsx/settings/general/page.tsx)
- ai-fusion-video-web/proxy.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/CorsProperties.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/vo/PasswordResetRequestVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/vo/PasswordResetSubmitVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/security/TokenService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/MailService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/security/SecurityConfigCorsTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/security/TokenServiceTests.java
- docker-compose.separated.yml
- docker/nginx/default.conf

</details>



## Purpose & Scope
This page documents the security architecture of the 融光 (AI Fusion Video) platform, focusing on the backend implementation using Spring Security, Redis-backed JWT dual-token management, CORS properties, authentication/registration/password-reset endpoints, `MailService`, and the `OwnerScope` multi-tenancy data isolation model.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java:1](), [ai-fusion-video/src/main/java/com/stonewu/fusion/security/TokenService.java:1]()

---

## JWT Dual-Token Strategy & TokenService

The system employs a **JWT Dual-Token Strategy** (Access Token + Refresh Token) backed by Redis to balance security and concurrent device sessions. Tokens are managed via `TokenService` [ai-fusion-video/src/main/java/com/stonewu/fusion/security/TokenService.java:18-29]().

### Token Lifecycle & Redis Keys
1. **Access Token**: Short-lived token valid for 2 hours (`ACCESS_TOKEN_EXPIRE_HOURS = 2`), used for authenticating API requests via the `Authorization: Bearer` header [ai-fusion-video/src/main/java/com/stonewu/fusion/security/TokenService.java:31-38]().
2. **Refresh Token**: Long-lived token valid for 7 days (`REFRESH_TOKEN_EXPIRE_DAYS = 7`), used to obtain a new Access Token session without re-authenticating credentials [ai-fusion-video/src/main/java/com/stonewu/fusion/security/TokenService.java:39-40]().
3. **Session Management**: Redis stores `TokenSession` objects (`userId`, `username`, `currentTeamId`), mapped via prefixes such as `fusion:token:` and `fusion:refresh_token:`, enabling isolated session rotation and multi-device login support [ai-fusion-video/src/main/java/com/stonewu/fusion/security/TokenService.java:31-52]() & [ai-fusion-video/src/test/java/com/stonewu/fusion/security/TokenServiceTests.java:49-71]().

**Token Generation and Refresh Flow**
```mermaid
sequenceDiagram
    participant FE as "Next.js Frontend"
    participant AC as "AuthController"
    participant TS as "TokenService"
    participant Redis as "StringRedisTemplate"

    FE->>AC: POST /api/auth/login (username, password)
    AC->>TS: createToken(userId, username, currentTeamId) [TokenService.java:75]
    TS->>Redis: opsForValue().set(fusion:token:..., userValue, 2h)
    TS->>Redis: opsForValue().set(fusion:refresh_token:..., userValue, 7d)
    TS-->>AC: TokenPair (accessToken, refreshToken, expiresIn)
    AC-->>FE: CommonResult<LoginRespVO>
    
    Note over FE,Redis: Token Refresh Flow
    FE->>AC: POST /api/auth/refresh (refreshToken)
    AC->>TS: refreshAccessToken(refreshToken) [TokenService.java:117]
    TS->>Redis: getRefreshTokenSession(refreshToken)
    TS->>Redis: delete old accessToken & refreshToken mapping
    TS->>TS: createToken(...) for rotated session
    TS-->>AC: New TokenPair
    AC-->>FE: CommonResult<LoginRespVO>
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/security/TokenService.java:75-136](), [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:65-103]()

---

## Spring Security Configuration & CORS Properties

The core security configuration is defined in `SecurityConfig`, establishing stateless session management, a security filter chain, and CORS policies driven by `CorsProperties` [ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java:30-45]().

### Security Filter Chain & Permitted Endpoints
* **Stateless Policy**: `SessionCreationPolicy.STATELESS` ensures no HTTP sessions are created [ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java:45]().
* **Public Endpoints**: Unauthenticated access is permitted for `/api/auth/login`, `/api/auth/register`, `/api/auth/refresh`, `/api/auth/reset-password/**`, `/api/system/init/**`, Swagger UI, Actuator, `/media/**`, and `/art-styles/**` [ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java:49-61]().
* **Exception Handlers**: Custom JSON error responses are written for 401 Unauthorized (`未登录或登录已过期`) and 403 Forbidden (`没有权限访问`) [ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java:64-78]().

### CORS Configuration
`CorsProperties` (`app.cors`) manages allowed origin patterns [ai-fusion-video/src/main/java/com/stonewu/fusion/config/CorsProperties.java:14-20](). `SecurityConfig.corsConfigurationSource()` handles legacy empty configurations (defaulting to `*`) and enforces that credential sharing (`setAllowCredentials`) is disabled when wildcard patterns (`*`) are active per CORS specifications [ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java:92-115]() & [ai-fusion-video/src/test/java/com/stonewu/fusion/security/SecurityConfigCorsTests.java:17-62]().

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java:1](), [ai-fusion-video/src/main/java/com/stonewu/fusion/config/CorsProperties.java:1](), [ai-fusion-video/src/test/java/com/stonewu/fusion/security/SecurityConfigCorsTests.java:1]()

---

## Authentication, Registration & Password Reset Endpoints

`AuthController` exposes system authentication, profile management, registration, and password recovery endpoints under `/api/auth` [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:51-55]().

### Key Endpoints
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/auth/login` | POST | Authenticates credentials via `AuthenticationManager`, returning `LoginRespVO` with token pair [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:65-77](). |
| `/api/auth/register` | POST | Registers a new user account if system registration is enabled [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:79-89](). |
| `/api/auth/refresh` | POST | Refreshes access tokens via `TokenService.refreshAccessToken()` [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:91-103](). |
| `/api/auth/logout` | POST | Revokes the current token session in Redis [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:105-113](). |
| `/api/auth/user-info` | GET | Returns the authenticated user's profile and role codes [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:115-134](). |
| `/api/auth/reset-password/**` | POST | Handles password reset requests and submission via `MailService`. |

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:1-157]()

---

## MailService & System Initialization

System initialization and administrative bootstrapping are controlled by `UserService` and `SystemConfigService`.

### Initialization & Registration Guards
* **System Initialization**: Before login or registration is available, `/api/system/init/status` checks `userService.isInitialized()`. If uninitialized, the frontend redirects to `/setup` to create the initial `admin` user and default team [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:38-71]() & [ai-fusion-video-web/app/(auth)/login/page.tsx:29-43]().
* **Mail & Password Reset**: `MailService` integrates with SMTP properties (`mail_smtp_host`, `mail_smtp_port`, `mail_username`, `mail_password`, `mail_ssl`) configured in system settings to dispatch verification codes and password reset links.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:38-71](), [ai-fusion-video-web/app/(auth)/login/page.tsx:14-50]()

---

## OwnerScope Multi-Tenancy

The platform uses a multi-tenant architecture where domain entities are isolated by team scopes using the `OwnerScope` model.

### Team Context and Data Isolation
When a user authenticates or switches teams, `currentTeamId` is embedded into the `TokenSession` [ai-fusion-video/src/main/java/com/stonewu/fusion/security/TokenService.java:48-52](). Service layers retrieve this context via `SecurityUtils` to construct an `OwnerScope` (Type 2 = Team) that filters database queries across resources such as projects, scripts, storyboards, and assets [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-98]().

**Data Isolation & OwnerScope Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        SecurityUtils["SecurityUtils.getCurrentTeamId()"]
        TeamService["TeamService.getRequiredCurrentOwnerScopeByUser()"]
        TokenSession["TokenSession.currentTeamId"]
    end

    subgraph "Database Space"
        AFV_TEAM["afv_team table"]
        AFV_TEAM_MEMBER["afv_team_member table"]
        ResourceTable["Resource Tables (Project, Script, Storyboard, Asset)"]
    end

    TokenSession -->|Provides| SecurityUtils
    SecurityUtils -->|Used by| TeamService
    TeamService -->|Constructs| OwnerScope["OwnerScope (Type=2, ID=TeamID)"]
    OwnerScope -->|Filters| ResourceTable
    AFV_TEAM_MEMBER -->|Validates| AFV_TEAM
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-98](), [ai-fusion-video/src/main/java/com/stonewu/fusion/security/TokenService.java:48-52]()

---

# Page: AI Provider Layer

# AI Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(dashboard)/settings/_shared.ts/settings/_shared.ts)
- ai-fusion-video-web/components/dashboard/generation-model-capabilities-result.tsx
- ai-fusion-video-web/lib/api/ai-model.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiModelController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiModelCreateReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiModelRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiModelUpdateReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/RemoteModelVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AiModel.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/ApiConfig.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AiModelService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ApiConfigService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/dashscope/DashScopeGenerationSupport.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/googleflow/GoogleFlowReverseApiClient.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/AbstractAiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/AiProviderContextFactory.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/DashScopeAiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/GeminiAiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/GoogleFlowReverseApiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/OllamaAiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/OpenAiCompatibleAiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/OpenAiResponsesAgentScopeModel.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/VertexAiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/proxy/AiProxySupport.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/VersionCheckService.java
- ai-fusion-video/src/main/resources/model-presets/openai/image.json
- ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaDependencyContractTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/AiModelServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/AiStreamRedisServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProviderTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/GeminiAiProviderTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/OpenAiCompatibleAiProviderTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/tool/GetGenerationModelCapabilitiesToolExecutorTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityServiceTests.java

</details>



The AI Provider Layer is a decoupled abstraction within the 融光 (AI Fusion Video) backend that standardizes interactions with various Large Language Model (LLM) and Multi-Modal Model (LMM) providers. It bridges the gap between heterogeneous vendor APIs and internal orchestrations like `AgentScope` execution and media generation pipelines.

## Core Abstractions

The system uses a provider-pattern to handle diverse requirements of different AI platforms, such as authentication headers, URL normalization, and model-specific parameter mapping.

### AbstractAiProvider
The `AbstractAiProvider` class serves as the base implementation for all AI connectors, providing shared utility methods for URL normalization, config parsing, and reasoning parameter handling.
- Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/AbstractAiProvider.java:1-50`

### AiProvider Interface and Context
Concrete providers implement the `AiProvider` interface to expose conversational chat models, AgentScope-compatible models (`createAgentScopeModel`), and remote model discovery (`listRemoteModels`). Configuration and credential data are encapsulated inside `AiProviderContext`.
- Sources: `ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProviderTests.java:25-34`

**Diagram: Provider Resolution and Instantiation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["UserConfiguresAiModel"] --> ApiCall["ApiConfigServiceSaveReq"]
    end

    subgraph "Code Entity Space"
        ApiConfig["ApiConfig entity"] --> ContextFactory["AiProviderContextFactory"]
        ContextFactory --> ProviderRegistry["AiProviderRegistry"]
        ProviderRegistry -->|platform=anthropic| AnthropicImpl["AnthropicAiProvider"]
        ProviderRegistry -->|platform=gemini| GeminiImpl["GeminiAiProvider"]
        ProviderRegistry -->|platform=openai_compatible| OpenAiImpl["OpenAiCompatibleAiProvider"]
        AnthropicImpl --> AnthropicModel["AnthropicChatModel"]
        GeminiImpl --> GeminiModel["GeminiChatModel"]
    end

    UserReq -.-> ApiConfig
```
Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProvider.java:28-80]`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/GeminiAiProvider.java:41-92]()

---

## Concrete Provider Implementations

The platform supports a wide array of providers, each tailored to specific platform idioms. Supported platforms are defined in `PLATFORM_OPTIONS`.
- Sources: `ai-fusion-video-web/lib/api/ai-model.ts:200-211]()`

| Provider Class | Platform Key | Supported Capabilities |
| :--- | :--- | :--- |
| `OpenAiCompatibleAiProvider` | `openai_compatible` | OpenAI, DeepSeek, Groq, and local proxies. |
| `AnthropicAiProvider` | `anthropic` | Native Claude API with reasoning (`thinking`) support. |
| `GeminiAiProvider` | `gemini` | Google Developer API (Generative Language) with tool-call formatting. |
| `VertexAiProvider` | `vertex_ai` | Enterprise Google Cloud Vertex AI (Gemini & Imagen). |
| `OllamaAiProvider` | `ollama` | Local model serving via Ollama API. |
| `DashScopeAiProvider` | `dashscope` | Alibaba Cloud (Qwen) native API. |
| `GoogleFlowReverseApiProvider`| `GoogleFlowReverseApi`| Reverse-engineered internal APIs for alias image/video models. |

### Anthropic Implementation
`AnthropicAiProvider` integrates the native Anthropic SDK, configuring `thinking` tokens and reasoning options (`reasoningEffort`) through custom formatters like `ReasoningEffortAnthropicFormatter`.
- Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProvider.java:28-144]`, `ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProviderTests.java:21-125]()

### Gemini Implementation
`GeminiAiProvider` initializes the Google GenAI client and uses `ToolCallOrderedGeminiFormatter` to order parallel tool results and map reasoning levels to `ThinkingConfig`.
- Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/GeminiAiProvider.java:41-124]`, `ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/GeminiAiProviderTests.java:31-98]()

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProvider.java:28-144]`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/GeminiAiProvider.java:41-124]()`

---

## Proxy Support & Network Routing

The AI layer supports routing requests through proxies on a per-configuration basis using `AiProxySupport`.
- `AiProxySupport` constructs proxied HTTP clients (`OkHttpClient`, `RestClient`, `WebClient`) supporting standard HTTP and SOCKS5 proxies.
- Credential propagation handles proxy username and password authentication.
- Sources: `ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProviderTests.java:43-90]()`

Sources: `ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProviderTests.java:43-90]()`

---

## ApiConfig and AiModel Entities

Providers are backed by database entities managed via `ApiConfigService` and `AiModelService`.
- **`ApiConfig`**: Represents endpoint connectivity settings, including `apiUrl`, `apiKey`, and proxy configurations (`proxyHost`, `proxyPort`, etc.).
- **`AiModel`**: Represents specific models mapped to an `ApiConfig`, tracking attributes like `modelProtocol`, `capabilityPresetCode`, `multimodalInputTypes`, and `supportReasoning`.
- Sources: `ai-fusion-video-web/lib/api/ai-model.ts:10-34]`, `ai-fusion-video-web/lib/api/ai-model.ts:141-163]()`

Sources: `ai-fusion-video-web/lib/api/ai-model.ts:10-163]`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AiModelService.java:29-112]()`

---

## Model Presets and Capability Services

To prevent invalid tasks from reaching vendor APIs, capabilities are validated prior to execution.

### GenerationModelCapabilityService
`GenerationModelCapabilityService` resolves image and video model capabilities by merging static model presets with dynamic database configurations stored in `AiModel`.
- Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityService.java:26-77]`
- Unit tests verify preset capabilities for OpenAI models (`gpt-image-1`, `gpt-image-2`), Agnes image variants, and video generation models.
- Sources: `ai-fusion-video/src/test/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityServiceTests.java:25-146]()`

### Capability Tool Executors
The backend exposes tools like `GetGenerationModelCapabilitiesToolExecutor` to allow agents to query current image and video generation model limits dynamically during task planning.
- Sources: `ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/tool/GetGenerationModelCapabilitiesToolExecutorTests.java:21-79]()`

**Diagram: Capability Resolution and Validation Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        Executor["GetGenerationModelCapabilitiesToolExecutor"] --> ModelService["AiModelService"]
        ModelService --> CapService["GenerationModelCapabilityService"]
        CapService --> Resolver["AiModelMetadataResolver"]
        CapService --> PresetService["ModelPresetService"]
        CapService --> MergedConfig["JSONObject mergedConfig"]
    end

    subgraph "Validation Output"
        MergedConfig --> ImageCap["ImageModelCapability"]
        MergedConfig --> VideoCap["VideoModelCapability"]
    end
```
Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityService.java:48-124]`, `ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/tool/GetGenerationModelCapabilitiesToolExecutorTests.java:67-78]()`

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityService.java:26-127]`, `ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/tool/GetGenerationModelCapabilitiesToolExecutorTests.java:21-100]()`

---

## Frontend Integration

Users manage AI providers and models through the settings interface.
- **Platform Fields**: `getPlatformFields` in `ai-fusion-video-web/app/(dashboard)/settings/_shared.ts` defines dynamic form schemas per platform (e.g., `openai_compatible`, `vertex_ai`, `gemini`, `anthropic`, `comfyui`).
- **Data Types**: TypeScript interfaces `AiModel`, `ApiConfig`, and `ModelPreset` model the backend entities in `ai-fusion-video-web/lib/api/ai-model.ts`.
- Sources: `ai-fusion-video-web/app/(dashboard)/settings/_shared.ts:61-169]`, `ai-fusion-video-web/lib/api/ai-model.ts:10-108]()`

Sources: `ai-fusion-video-web/app/(dashboard)/settings/_shared.ts:61-169]`, `ai-fusion-video-web/lib/api/ai-model.ts:10-108]()`

---

# Page: AgentScope Multi-Agent System

# AgentScope Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(dashboard)/dashboard/page.tsx/dashboard/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills/skill-import-dialog.tsx/settings/agents/_components/skills/skill-import-dialog.tsx)
- ai-fusion-video-web/lib/api/agent-config.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeV2Properties.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AgentSkillImportReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiChatReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentConversationService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopePipelineRunService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/context/AgentConversationContext.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/context/AgentRunContext.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/context/AgentScopeRuntimeContextFactory.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/context/AgentScopeRuntimeContextRequest.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/context/AuthenticatedUserContext.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/context/CancellationContext.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/context/ContextValues.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/context/PipelineRequestContext.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/context/ProjectContext.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/context/ToolExecutionContext.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentKernelSpecFactory.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentScopeHarnessFactory.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentSessionSerialGate.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/DefaultAgentScopeHarnessInvoker.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/HarnessLeaseCache.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/PlatformAgentKernelToolRegistry.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/mcp/AgentScopeMcpRegistry.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentScopeSkillRegistry.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/controller/ai/AgentConfigurationControllerSkillImportTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/controller/ai/AiAssistantControllerTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeNoToolKernelIntegrationTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/AgentScopePipelineRunServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/context/AgentScopeRuntimeContextFactoryTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentKernelSpecFactoryTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentScopeHarnessFactoryTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/kernel/DefaultAgentScopeHarnessInvokerTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentScopeSkillRegistryTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillServiceTests.java
- ai-fusion-video/src/test/resources/agentscope/skills/test-skill/SKILL.md

</details>



The 融光 (AI Fusion Video) platform utilizes **AgentScope v2**, a reactive, message-driven multi-agent execution runtime built on Project Reactor [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeNoToolKernelIntegrationTests.java:1-40](). The system implements immutable kernel definitions, execution run isolation, durable state persistence, and real-time Server-Sent Events (SSE) streaming.

## System Architecture & Kernel Harness

The core runtime relies on `AgentScopeHarnessFactory`, which builds and manages execution harnesses (`HarnessAgent`) using immutable `AgentKernelSpec` and `AgentKernelKey` specifications [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentScopeHarnessFactory.java:27-108](). The harness architecture separates the kernel definition (agent prompt, model configuration fingerprint, tool manifests, and whitelists) from runtime execution state.

### Code-to-System Mapping: Kernel & Harness

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt & Request Parameters"]
    end

    subgraph "Code Entity Space (Kernel & Harness)"
        SpecFactory["AgentKernelSpecFactory"]
        KernelSpec["AgentKernelSpec"]
        HarnessFactory["AgentScopeHarnessFactory"]
        HarnessAgent["HarnessAgent"]
        ModelFactory["AgentKernelModelFactory"]
    end

    subgraph "State & Storage"
        StateStore["AgentStateStore (MySQL / In-Memory)"]
    end

    UserPrompt --> SpecFactory
    SpecFactory --> KernelSpec
    KernelSpec --> HarnessFactory
    ModelFactory --> HarnessFactory
    HarnessFactory --> HarnessAgent
    HarnessAgent --> StateStore
```
**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentScopeHarnessFactory.java:27-143](), [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentScopeHarnessFactoryTests.java:31-135]()

## Runtime Context & Conversation Service

Context is threaded through the execution lifecycle via `RuntimeContext` builders, associating user authentication (`AuthenticatedUserContext`), active projects (`ProjectContext`), and cancellation tokens (`CancellationContext`) [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentConversationService.java:27-99](). 

The `AgentConversationService` manages conversation indexing, metadata updates, state cleanup policies, and ownership validation for all assistant sessions [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentConversationService.java:38-132]().

### Code-to-System Mapping: Context & Conversation

```mermaid
graph LR
    subgraph "Natural Language Space"
        ChatInput["Chat Conversation Stream"]
    end

    subgraph "Code Entity Space (Context & Service)"
        ConvService["AgentConversationService"]
        ConvMapper["AgentConversationMapper"]
        ContextFactory["AgentScopeRuntimeContextFactory"]
        RuntimeCtx["RuntimeContext"]
    end

    subgraph "Database Layer"
        MySQLConv["afv_agent_conversation"]
    end

    ChatInput --> ConvService
    ConvService --> ConvMapper
    ConvMapper --> MySQLConv
    ChatInput --> ContextFactory
    ContextFactory --> RuntimeCtx
```
**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentConversationService.java:27-144](), [ai-fusion-video-web/lib/api/agent-config.ts:1-220]()

## Pipeline Run Service & SSE Delivery

Long-running agent workflows and media pipelines are coordinated through `AgentScopePipelineRunService` and delivered to clients via reactive SSE endpoints [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentConversationService.java:17-19](). Event streams are buffered and synchronized via Redis stream services (`AiStreamRedisService`), allowing clients to reconnect and resume streams using run cursors [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java:50-63]().

For configuration management of workspaces, skill repositories, and MCP servers, the backend provides administrative and user endpoints under `/api/ai/agent-config/*` [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java:50-148]().

**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java:50-148](), [ai-fusion-video-web/lib/api/agent-config.ts:1-220]()

---

## Child Pages

The AgentScope multi-agent system is documented in detail across the following sub-pages:

- [Agent Tools Reference](#2.3.1) — Catalog of `ToolExecutor` implementations, tool/sub-agent adapters, tool execution context, confirmation workflow, and capability query tools.
- [Agent Prompt System](#2.3.2) — System prompt files under `resources/prompts/agents/`, `AiAgentRegistry`, agent type identifiers, and override prompts for sub-agents.
- [Durable Agent Runtime: Runs, Events & Projection](#2.3.3) — Deep dive into the durable execution core: `AgentRun`/`AgentEvent` journal, `MySqlAgentEventJournal`, chunk coalescing, message projection, replay, terminal coordination, run leases/fencing, cancellation, reconciliation, and model call usage settlement.
- [Agent State Store & Fail-Closed Guards](#2.3.4) — AgentScope state persistence: `AgentScopeStateStoreFactory`, `FailClosedAgentStateStore`, `StateStoreFailureGuard`, `AgentStatePreflight`, guarded chat model, shutdown recovery bridge, and runtime schedulers.
- [Skills, MCP & Agent Workspace](#2.3.5) — AgentScope skill repository (classpath + user skills), `SKILL.md` format, `AgentSkillImportService`, MCP server registry, agent workspace base store, and the agents settings UI.
- [Pipeline & Assistant APIs (SSE)](#2.3.6) — `AiPipelineController` and `AiAssistantController` endpoints, SSE streaming via Redis (`AiStreamRedisService`), run cursors, status/resume semantics.

---

# Page: Agent Tools Reference

# Agent Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/components/dashboard/agent-pipeline/state.test.ts
- ai-fusion-video-web/components/dashboard/generation-model-capabilities-result.tsx
- ai-fusion-video-web/components/dashboard/shared/tool-call-argument-metadata.ts
- ai-fusion-video-web/components/dashboard/shared/tool-call-arguments.tsx
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeSubAgentToolAdapter.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityService.java
- ai-fusion-video/src/main/resources/model-presets/openai/image.json
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/tool/GetGenerationModelCapabilitiesToolExecutorTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityServiceTests.java

</details>



The Agent Tools Reference catalogs the `ToolExecutor` implementations, tool/sub-agent adapters, tool execution context, confirmation workflow, and capability query tools that empower the multi-agent system to interact with core domain entities and generation services.

## Tool Execution Framework

The system utilizes a registry-based approach managed by `ToolExecutorRegistry` to bridge natural language reasoning (LLM) and Java service logic.

### ToolExecutor Interface and Execution Context
Every tool implements the `ToolExecutor` interface, which defines identity, description, parameter schemas, and permission risk profiles `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java:42-118]()`.

*   **`ToolExecutor`**: Declares `getToolName()`, `getDisplayName()`, `getToolDescription()`, `getParametersSchema()`, and `execute(String toolInput, ToolExecutionContext context)` `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java:44-118]()`.
*   **`ToolExecutionContext`**: Explicitly passes user identity (`userId`) and tenant scoping (`ownerType`, `ownerId`) without relying on thread-local `SecurityContext`, ensuring thread safety in asynchronous and distributed pipeline executions.

**Natural Language to Code Entity Space Mapping (Standard Tool)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Decision: \"Create Character\""]
        B["ToolCallParam: create_asset"]
    end

    subgraph "Tool Execution Layer"
        C["AgentScopeToolAdapter"]
        D["ToolExecutorRegistry"]
        E["AssetCreateToolExecutor"]
        F["ToolExecutionContext"]
    end

    subgraph "Code Entity Space"
        G["AssetService.create()"]
        H["afv_asset (Database)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E -- "Passes" --> F
    E --> G
    G --> H
```
Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java:42-118]`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java:28-77]()`

---

## AgentScope Adapters

Platform tools are adapted to the strict AgentScope V2 `ToolBase` contract through specialized adapter classes.

### AgentScopeToolAdapter
`AgentScopeToolAdapter` wraps any `ToolExecutor` as an AgentScope-compatible tool `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java:28-46]`. It integrates:
*   **Run Lease Enforcement**: Calls `RunLeaseGuard.assertLease()` before and after invocation to maintain multi-instance coordination and fencing `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java:70-74]()`.
*   **Cancellation Checkpoints**: Integrates with `CancellationContext` to abort execution immediately if the run is cancelled `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java:53-53]()`.
*   **Scheduler Isolation**: Dispatches blocking tool execution onto an isolated `toolScheduler` `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeToolAdapter.java:68-68]()`.

### AgentScopeSubAgentToolAdapter
`AgentScopeSubAgentToolAdapter` executes a durable platform-managed child harness run as an AgentScope V2 tool call `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeSubAgentToolAdapter.java:36-60]()`.

**Sub-Agent Tool Execution Flow**
```mermaid
graph TD
    subgraph "Parent Agent Scope"
        A["AgentScopeSubAgentToolAdapter"]
        B["AgentKernelSpecFactory.createChild()"]
    end

    subgraph "Platform Sub-Agent Port"
        C["PlatformSubAgentRunPort.start()"]
        D["PlatformSubAgentRunPort.awaitCompletion()"]
    end

    subgraph "Child Harness Run"
        E["Child Agent Kernel Execution"]
        F["AgentRunStatus.COMPLETED"]
    end

    A --> B
    B --> C
    C --> E
    E --> F
    F --> D
    D --> A
```
Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeSubAgentToolAdapter.java:36-104]()`

---

## Confirmation Workflow & Risk Management

Tools declare their permission risk via `ToolPermissionRisk` and `getPermissionRisk(Map<String, Object> toolInput)` `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java:90-103]()`.

*   **`READ_ONLY`**: Automatically approved by default policy.
*   **`EDIT`**: Triggers user confirmation prompts if configured in the workspace policy.
*   **`HIGH_RISK`**: Automatically flagged for destructive operations (e.g., matching keywords like `delete`, `remove`, `destroy`, `drop`, `purge`) and remains gated even under permissive settings `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ToolExecutor.java:94-101]()`.

Frontend event reduction tracks confirmation cycles (`USER_CONFIRMATION_REQUIRED`, `USER_CONFIRM_RESULT`), ensuring parallel tool confirmations merge into exact batches and rejected decisions terminate cleanly `[ai-fusion-video-web/components/dashboard/agent-pipeline/state.test.ts:73-193]()`.

---

## Capability Query Tools

The system provides dedicated query tools to inspect model capabilities dynamically before dispatching generation tasks.

### GetGenerationModelCapabilitiesToolExecutor
`GetGenerationModelCapabilitiesToolExecutor` queries default or model-specific generation parameters (supported image resolutions, reference image constraints, aspect ratios, and video frame requirements) via `GenerationModelCapabilityService` `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/generation/GetGenerationModelCapabilitiesToolExecutor.java]`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityService.java:48-127]()`.

| Tool Name | Class | Purpose |
| :--- | :--- | :--- |
| `get_generation_model_capabilities` | `GetGenerationModelCapabilitiesToolExecutor` | Returns active image and video model constraints and configuration payloads `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/generation/GetGenerationModelCapabilitiesToolExecutor.java]()`. |

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/generation/GetGenerationModelCapabilitiesToolExecutor.java]()`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/GenerationModelCapabilityService.java:26-127]()`

---

## Core Domain Tool Catalogs

### Asset Management Tools
*   **`create_asset`**: Creates a single character, scene, or prop entity `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/AssetCreateToolExecutor.java:31-31]()`.
*   **`batch_create_assets`**: Extracts and bulk-creates multiple assets from script text (up to 10) `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/BatchCreateAssetsToolExecutor.java:31-38]()`.
*   **`update_asset`**: Merges updates into existing asset records `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/AssetUpdateToolExecutor.java:24-42]()`.
*   **`list_project_assets`**: Retrieves project assets and associated sub-items `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/ListProjectAssetsToolExecutor.java:30-44]()`.

### Project, Script & Storyboard Tools
*   **`list_my_projects`**: Lists available projects for scoping `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/ListProjectsToolExecutor.java:27-41]()`.
*   **`get_project`**: Retrieves project settings and art style preset configurations `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/ProjectQueryToolExecutor.java:38-43]()`.
*   **`get_project_script`**: Accesses narrative episodes and raw content `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/GetProjectScriptToolExecutor.java:34-48]()`.
*   **`list_project_storyboards`**: Queries storyboard versions and shot lists `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/ListProjectStoryboardsToolExecutor.java:30-45]()`.

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/AssetCreateToolExecutor.java:24-137]()`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/BatchCreateAssetsToolExecutor.java:31-94]()`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/tool/GetProjectScriptToolExecutor.java:34-48]()`

---

# Page: Agent Prompt System

# Agent Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-sidebar.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-sidebar.tsx)
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java
- ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md
- ai-fusion-video/src/main/resources/prompts/agents/episode-scene-writer.system.md
- ai-fusion-video/src/main/resources/prompts/agents/episode-script-creator.system.md
- ai-fusion-video/src/main/resources/prompts/agents/episode-storyboard-writer.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-full-parse.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-full-parse_episode-scene-writer.override.md
- ai-fusion-video/src/main/resources/prompts/agents/script-story-to-script.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-story-to-script_episode-script-creator.override.md
- ai-fusion-video/src/main/resources/prompts/agents/script-to-storyboard.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-to-storyboard_episode-storyboard-writer.override.md
- ai-fusion-video/src/main/resources/prompts/agents/storyboard-video-executor.system.md
- ai-fusion-video/src/main/resources/prompts/agents/storyboard-video-gen.system.md

</details>



The **Agent Prompt System** is the cognitive backbone of the 融光 (AI Fusion Video) multi-agent architecture. It manages the specialized system prompts that define agent behaviors, constraints, and tool-usage strategies. By utilizing a registry-based approach, the system decouples natural language instructions from execution logic, allowing for complex sub-agent orchestration and specialized prompt overrides.

## Core Implementation: AiAgentRegistry

The `AiAgentRegistry` class is the central repository for all AI agent definitions. It is responsible for loading prompt files from the classpath and registering them as `AiAgentDefinition` objects.

### Key Functions and Data Flow
- **`registerBuiltinAgents()`**: Statically defines all available agents, their toolsets, and their prompt file paths [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java:63-81]().
- **`loadPrompt(String fileName)`**: Reads Markdown-based prompt files from `resources/prompts/agents/` using UTF-8 encoding [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java:49-58]().
- **`AiAgentDefinition`**: A builder-pattern object that encapsulates an agent's `type` (unique identifier), `systemPrompt`, `toolNames`, and any `subAgentTools` [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java:85-108]().

### Diagram: Prompt Loading and Registration
This diagram illustrates how the code entities in `AiAgentRegistry` map to the physical prompt files and the resulting agent objects.

Title: Agent Definition and Prompt Loading Flow
```mermaid
graph TD
    subgraph "Resource Space (Markdown Files)"
        P1["script-full-parse.system.md"]
        P2["asset-image-executor.system.md"]
        P3["episode-scene-writer.system.md"]
    end

    subgraph "Code Entity Space (AiAgentRegistry)"
        Registry["AiAgentRegistry"]
        Load["loadPrompt(String fileName)"]
        Register["registerBuiltinAgents()"]
    end

    subgraph "Memory Space (Agent Definitions)"
        D1["AiAgentDefinition (type: script_full_parse)"]
        D2["AiAgentDefinition (type: asset_image_executor)"]
        D3["AiAgentDefinition (type: episode_scene_writer)"]
    end

    P1 --> Load
    P2 --> Load
    P3 --> Load
    Load --> Register
    Register --> D1
    Register --> D2
    Register --> D3
    Registry -- "manages" --> D1
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java:20-81]()

## Agent Type Identifiers

Each agent is identified by a unique `type` string, which determines its role in the pipeline and the specific system prompt it receives.

| Agent Type | Purpose | Primary System Prompt File |
|:---|:---|:---|
| `ai_media` | Default general assistant | `ai-media.system.md` |
| `script_full_parse` | Parses raw script text into structured episodes and assets | `script-full-parse.system.md` |
| `episode_scene_writer` | Specialized sub-agent for scene-by-scene script breakdown | `episode-scene-writer.system.md` |
| `episode_script_creator` | Generates full scenes and dialogue from outlines | `episode-script-creator.system.md` |
| `asset_image_executor` | Generates consistent AI images for specific assets | `asset-image-executor.system.md` |

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java:85-120](), [ai-fusion-video/src/main/resources/prompts/agents/script-full-parse.system.md:1-2]()

## Sub-Agent Specialization & Overrides

The system supports a hierarchical agent model where a "Parent Agent" can delegate tasks to "Sub-Agents." To ensure sub-agents behave correctly within a specific parent's context, the system utilizes **Override Prompts**.

### How Overrides Work
When an agent is invoked as a tool by another agent, the system checks for an `.override.md` file. For example:
- **Parent**: `script_full_parse`
- **Child**: `episode_scene_writer`
- **Override File**: `script-full-parse_episode-scene-writer.override.md` [ai-fusion-video/src/main/resources/prompts/agents/script-full-parse_episode-scene-writer.override.md:1-5]()

This override allows the `episode_scene_writer` to receive instructions specifically tailored for the `script_full_parse` workflow, such as stricter JSON formatting rules or specific asset matching logic.

### Diagram: Parent-Child Agent Delegation
This diagram shows the relationship between parent agents and their specialized sub-agent tools.

Title: Multi-Agent Delegation and Override Mapping
```mermaid
graph LR
    subgraph "Parent Agent: script_full_parse"
        Main["script-full-parse.system.md"]
        SubTool["SubAgentTool: episode_scene_writer"]
    end

    subgraph "Specialized Context"
        Override["script-full-parse_episode-scene-writer.override.md"]
    end

    subgraph "Child Agent: episode_scene_writer"
        Base["episode-scene-writer.system.md"]
    end

    Main -- "calls" --> SubTool
    SubTool -- "applies" --> Override
    Override -- "replaces/augments" --> Base
```
Sources: [ai-fusion-video/src/main/resources/prompts/agents/script-full-parse.system.md:39-44](), [ai-fusion-video/src/main/resources/prompts/agents/script-full-parse_episode-scene-writer.override.md:1-7]()

## Key Prompt Logic: Image Generation Pipeline

The `asset_image_executor` prompt contains complex logic for maintaining visual consistency across character, scene, and prop assets.

### Image Reference Logic
The prompt defines a strict hierarchy for `imageUrls` based on whether the asset is an "Initial" or "Derivative" (variant) item:
1. **Initial Item**: No reference image (unless a style reference is provided) [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:21-22]().
2. **Derivative Item**: Automatically queries the `initial` item's `imageUrl` and passes it as a reference to the AI model [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:23-24]().
3. **Style Reference**: Injected from the project's `artStyleInfo` [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:6-8]().

### Prompt Structure Requirements
The prompt enforces a specific structure for the final LLM output to ensure high-quality generation:
- **Prefix**: Style description + Reference image index and rules for style/content separation [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:21-25]().
- **Body**: Body proportions and subject type declaration [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:36-40]().
- **Background**: Strictly enforced neutral backgrounds (e.g., "pure solid white background, isolated on white background") for asset isolation [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:31-33]().

Sources: [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:1-51]()

---

# Page: Durable Agent Runtime: Runs, Events & Projection

# Durable Agent Runtime: Runs, Events & Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/components/dashboard/agent-pipeline/state.ts
- ai-fusion-video-web/components/dashboard/agent-pipeline/types.ts
- ai-fusion-video-web/components/dashboard/notification-panel/history.ts
- ai-fusion-video-web/components/dashboard/notification-panel/timeline.tsx
- ai-fusion-video-web/components/dashboard/shared/tool-call-argument-model.test.ts
- ai-fusion-video-web/components/dashboard/shared/tool-call-argument-model.ts
- ai-fusion-video-web/components/dashboard/shared/tool-call-card.tsx
- ai-fusion-video-web/lib/api/ai-assistant.ts
- ai-fusion-video-web/lib/store/assistant-connection-coordinator.ts
- ai-fusion-video-web/lib/store/assistant-runtime.ts
- ai-fusion-video-web/lib/store/pipeline-timeline.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentUsageSettlementConfiguration.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentConversation.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentEvent.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentMessage.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentModelCallUsage.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentRun.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/enums/ai/AgentModelCallStatus.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/enums/ai/AgentRuntimeErrorCode.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/enums/ai/AgentTerminalOutputType.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentConversationMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentEventMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentMessageMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentModelCallUsageMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/AgentEventRepository.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/AgentModelCallUsageRepository.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/AgentRunRepository.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MybatisAgentModelCallUsageRepository.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentMessageService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventChunkCoalescer.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventEnvelopeSanitizer.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventJournal.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentExecutionHandle.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunMaintenanceScheduler.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunReconciliationService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunReplayService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentScopeEventMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentWaitingStatePort.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AuditLedgerModelUsageSettlementAdapter.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/CancellationCoordinator.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/DefaultRunExecutionSupervisor.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/DurableAgentWaitingStateService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/ModelUsageSettlementPort.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/MySqlAgentEventJournal.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/MySqlRunTerminalCoordinator.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/OwnedExecutionRegistry.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/PlatformSubAgentRunService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/ReplayWakeGate.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/RunLeaseGuard.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/RunTerminalCoordinator.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/AgentEventEnvelope.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/CommittedAgentEvent.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/ModelCallIdentityConflictException.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/NormalizedModelUsage.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/PendingConfirmation.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/PendingExternalExecution.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/ResumeConfirmationCommand.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/ResumeExternalCommand.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/SystemTerminalActor.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/WaitingCheckpoint.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentFencingCancellationIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentJournalTerminalIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentOwnedJournalTakeoverIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentProjectionRecoveryIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentWaitingStateIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/PlatformSubAgentRunServiceIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/AgentMessageServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentConfirmationExpiryCoordinatorTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentEventChunkCoalescerTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentScopeEventMapperTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/RunExecutionSupervisorTests.java

</details>



## Purpose and Scope
This page provides a deep technical dive into the durable execution core of the `ai-fusion-video` (融光) backend. It covers the journaling subsystem (`AgentRun` and `AgentEvent`), database repositories (`MySqlAgentEventRepository`, `AgentRunMapper`, `AgentEventMapper`), chunk coalescing, event sanitization, deterministic message projection (`AgentMessageProjectionService`), run replay (`AgentRunReplayService`), terminal coordination, run leases/fencing, cancellation, reconciliation, maintenance scheduling, waiting-state checkpoints, and model call usage settlement.

---

## 1. Agent Run Journal & Event Repositories
The durable agent runtime relies on an append-only event sourcing pattern stored in MySQL tables (`afv_agent_run` and `afv_agent_event`). 

- `AgentRun` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentRun.java:1-91]() tracks the lifecycle state, owner instance ID, owner epoch, sequence cursors (`next_sequence`, `projected_through_sequence`, `terminal_sequence`), and lease expirations (`lease_until`, `deadline_at`).
- `AgentEvent` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentEvent.java:1-55]() logs individual granular execution steps with sequence numbers, output types, payloads, and asynchronous publication tracking fields (`publish_required`, `publish_status`).
- `MySqlAgentEventRepository` [ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java:33-101]() implements row-lock operations (`FOR UPDATE`) to ensure thread-safe, fence-protected event appends and terminal transitions.
- `AgentRunMapper` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java:16-44]() provides MyBatis queries for locking runs and querying recovery candidates.

```mermaid
graph TD
    ClientReq["Client / Execution Task"] -->|Calls| Repo["MySqlAgentEventRepository"]
    Repo -->|Locks Row FOR UPDATE| RunMapper["AgentRunMapper"]
    RunMapper -->|Reads/Updates| RunTable[(afv_agent_run)]
    Repo -->|Appends Event| EventMapper["AgentEventMapper"]
    EventMapper -->|Inserts Row| EventTable[(afv_agent_event)]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class Repo,RunMapper,EventMapper,RunTable,EventTable default;
```
*Figure 1: Durable Journal Append Architecture using Code Entities*

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentRun.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentRun.java:1-91]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentEvent.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentEvent.java:1-55]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java:33-101]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java:16-44]()

---

## 2. Chunk Coalescing & Event Sanitization
Agent execution streams produce high-frequency delta events (such as `TEXT_BLOCK_DELTA` and `THINKING_BLOCK_DELTA`). To avoid exploding database storage and network bandwidth, the runtime implements chunk coalescing and envelope sanitization.

- `AgentEventChunkCoalescer` groups sequential text and reasoning deltas into consolidated blocks before final projection.
- `AgentEventEnvelopeSanitizer` strips sensitive internal keys and normalizes JSON structures in `AgentEventEnvelope`.
- `AgentScopeEventMapper` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentScopeEventMapper.java:43-84]() converts AgentScope core events into standardized `AgentEventEnvelope` instances.

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentScopeEventMapper.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentScopeEventMapper.java:43-84]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventChunkCoalescer.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventChunkCoalescer.java:1-50]()

---

## 3. Message Projection & Replay
The durable event journal acts as the absolute source of truth. User-facing conversation messages are projected deterministically from committed events.

- `AgentMessageProjectionService` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java:36-74]() reads committed event ranges via `AgentEventMapper` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentEventMapper.java:132-136]() and writes reconstructed `AgentMessage` records using `AgentMessageService` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentMessageService.java:83-96]().
- `AgentRunReplayService` handles event replay during agent recovery or crash resumption.

```mermaid
graph TD
    EventJournal[(afv_agent_event)] -->|Selects Range| EventMapper["AgentEventMapper"]
    EventMapper -->|Provides Events| ProjService["AgentMessageProjectionService"]
    ProjService -->|Builds Projection Key| MsgService["AgentMessageService"]
    MsgService -->|Persists Message| MsgMapper["AgentMessageMapper"]
    MsgMapper -->|Saves| MessageTable[(afv_agent_message)]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class EventJournal,EventMapper,ProjService,MsgService,MsgMapper,MessageTable default;
```
*Figure 2: Deterministic Message Projection Pipeline*

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java:36-100]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentEventMapper.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentEventMapper.java:132-136]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentMessageService.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentMessageService.java:83-96]()

---

## 4. Terminal Coordination, Leases, Fencing & Cancellation
To prevent split-brain execution across clustered Spring Boot nodes, runs are protected by ownership epochs and leases.

- `RunLeaseGuard` and `AgentRunMapper` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java:146-162]() enforce owner instance checks and lease validity (`owner_epoch`, `lease_until`).
- `RunTerminalCoordinator` / `MySqlRunTerminalCoordinator` handle successful, failed, or cancelled terminal state transitions.
- `CancellationCoordinator` manages graceful cancellation signals and user abort requests.

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentRunMapper.java:146-186]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/repository/ai/MySqlAgentEventRepository.java:71-101]()

---

## 5. Reconciliation, Maintenance & Waiting-State Checkpoints
Background schedulers ensure that abandoned or stuck runs are properly reconciled.

- `AgentRunReconciliationService` sweeps stale running instances and recovers unprojected terminal runs.
- `AgentRunMaintenanceScheduler` triggers periodic maintenance routines.
- `DurableAgentWaitingStateService` manages runs paused in `WAITING_CONFIRMATION` or `WAITING_EXTERNAL` states.

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java:76-89]()

---

## 6. Model Call Usage Settlement
Every LLM model invocation emits usage telemetry that is recorded for billing and quota tracking.

- `AgentModelCallUsage` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentModelCallUsage.java:1-50]() maps prompt tokens, completion tokens, and cost metrics to runs and conversations.
- `AgentModelCallUsageMapper` provides persistence for usage ledger items.

Sources:
- `ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentModelCallUsage.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentModelCallUsage.java:1-50]()
- `ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentModelCallUsageMapper.java` [ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentModelCallUsageMapper.java:1-30]()

---

# Page: Agent State Store & Fail-Closed Guards

# Agent State Store & Fail-Closed Guards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeConfiguration.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeProperties.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiAssistantController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentScopeHarnessInvoker.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/HarnessLease.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/message/AgentScopeMessageMapper.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeShutdownRecoveryBridge.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactory.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/InMemoryStateStoreFailureGuard.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreFailure.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreFailureGuard.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreGuardedChatModel.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreSlot.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRuntimeShutdownPort.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentScopeKernelLifecycle.java
- ai-fusion-video/src/main/resources/application-docker.yaml
- ai-fusion-video/src/main/resources/application-local.yaml
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/AgentConversationServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/kernel/HarnessLeaseCacheTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/message/AgentScopeMessageMapperTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulersTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeShutdownRecoveryBridgeTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactoryTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflightTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStoreTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreFailureGuardTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreGuardedChatModelTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentRuntimeShutdownPortTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentScopeKernelLifecycleTests.java

</details>



## Purpose and Scope
This section covers the persistence architecture of the AgentScope v2 multi-agent runtime within 融光 (AI Fusion Video). It details how agent state is stored, isolated, and protected against cascading storage failures using a fail-closed pattern. Key components include `AgentScopeStateStoreFactory` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactory.java:1-40] (supporting MySQL and in-memory modes), `FailClosedAgentStateStore` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java:1-134], `StateStoreFailureGuard`, `AgentStatePreflight` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:1-60], and bounded execution scheduling via `AgentRuntimeSchedulers` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java:1-146].

---

## 1. State Store Architecture & Factory

The state store layer abstracts AgentScope's key-value and session persistence operations. Depending on the active configuration profile (`application-local.yaml` [ai-fusion-video/src/main/resources/application-local.yaml:1-65] or `application-docker.yaml` [ai-fusion-video/src/main/resources/application-docker.yaml:1-35]), `AgentScopeRuntimeConfiguration` [ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeConfiguration.java:1-75] instantiates either an in-memory store or a MySQL-backed persistent store via `AgentScopeStateStoreFactory` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactory.java:1-40].

```mermaid
graph TD
    sub5["Config Layer"]
    sub5 --> A["AgentScopeRuntimeConfiguration"]
    A -->|"fusion.agentscope.v2.state.mode=mysql"| B["AgentScopeStateStoreFactory.createMysql"]
    A -->|"fusion.agentscope.v2.state.mode=in-memory"| C["AgentScopeStateStoreFactory.createInMemory"]
    B --> D["MysqlAgentStateStore"]
    C --> E["InMemoryAgentStateStore"]
    D --> F["FailClosedAgentStateStore"]
    E --> F
    F --> G["Primary AgentStateStore Bean"]
```
*Figure 1: State Store Factory instantiation and configuration mapping.*

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeConfiguration.java:19-75`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactory.java:11-40` [ai-fusion-video/src/main/config/AgentScopeRuntimeConfiguration.java:19-75]()

---

## 2. Fail-Closed Persistence & Guard Mechanics

To prevent partial state corruption or silent persistence failures during multi-agent workflows, `FailClosedAgentStateStore` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java:1-134] wraps any concrete `AgentStateStore` implementation. 

When an operation (such as `save`, `get`, `delete`, or `listSessionIds`) encounters a runtime exception from the underlying storage driver, the guard records the failure against a specific `StateStoreSlot` (`userId` and `sessionId`). Subsequent operations on the same slot immediately fail-closed with a cached `StateStoreFailure` without re-hitting the degraded storage provider.

```mermaid
sequenceDiagram
    participant Agent as "AgentScope Runtime"
    participant Store as "FailClosedAgentStateStore"
    participant Guard as "StateStoreFailureGuard"
    participant Delegate as "MysqlAgentStateStore"

    Agent->>Store: save(userId, sessionId, key, state)
    Store->>Guard: checkSlot(slot)
    Store->>Delegate: save(...)
    alt Storage Failure
        Delegate-->>Store: RuntimeException (e.g. Connection Error)
        Store->>Guard: record(slot, operation, failure)
        Guard-->>Store: StateStoreFailure
        Store-->>Agent: throw StateStoreFailure
    else Success
        Delegate-->>Store: void
        Store-->>Agent: success
    end
```
*Figure 2: Fail-closed interception and exception containment flow.*

Framework-level anonymous bootstrap reads (such as loading `agent_state`, `toolkit_activeGroups`, or `memory_messages` during initial harness setup where `userId` is null) are intercepted and short-circuited to return empty structures without triggering storage lookups [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java:121-134].

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java:14-134`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/StateStoreFailureGuard.java:1-50` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/FailClosedAgentStateStore.java:14-134]()

---

## 3. Preflight Checks & Session Deletion

Before executing agent pipelines or handling conversation deletion requests, `AgentStatePreflight` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:1-60] validates store health and clears any stale slot failure states.

- `check(RuntimeContext context)`: Validates that the backing store is reachable for the given user/session slot by invoking `store.exists(...)` on the dedicated state thread scheduler [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:24-36].
- `deleteSession(String runtimeUserId, String sessionId)`: Clears recorded failures for the slot and purges all state records associated with the target session [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:38-51].

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:10-60` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentStatePreflight.java:10-59]()

---

## 4. Runtime Schedulers & Bulkhead Isolation

AgentScope runtime operations are segregated across four dedicated, bounded thread pools owned by `AgentRuntimeSchedulers` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java:1-146]. This prevents blocking input/output operations (such as database queries or external model HTTP calls) from starving the reactive event loop.

| Scheduler Name | Default Threads | Queue Capacity | Overload Error Code | Purpose |
| -------------- | --------------- | -------------- | ------------------- | ------- |
| `agent-state` | `4` to `32` | `512` | `AGENT_STATE_SCHEDULER_OVERLOADED` | State store read/write operations |
| `agent-journal` | `4` to `32` | `2048` | `AGENT_JOURNAL_SCHEDULER_OVERLOADED` | Event journal persistence |
| `agent-model-blocking` | `8` to `64` | `256` | `AGENT_MODEL_BLOCKING_SCHEDULER_OVERLOADED` | Synchronous AI model calls |
| `agent-tool-blocking` | `8` to `64` | `256` | `AGENT_TOOL_BLOCKING_SCHEDULER_OVERLOADED` | Tool execution handlers |

Thread counts scale dynamically based on available processor cores defined in `AgentScopeRuntimeProperties` [ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeProperties.java:1-78]. When a queue reaches capacity, a `SchedulerOverloadedException` is raised, triggering bulkhead rejection metrics [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java:98-106].

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java:20-146`, `ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeProperties.java:8-78` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/runtime/AgentRuntimeSchedulers.java:20-146]()

---

# Page: Skills, MCP & Agent Workspace

# Skills, MCP & Agent Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(dashboard)/settings/agents/_components/mcp-servers-section.tsx/settings/agents/_components/mcp-servers-section.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills-section.tsx/settings/agents/_components/skills-section.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills/skill-import-dialog.tsx/settings/agents/_components/skills/skill-import-dialog.tsx)
- ai-fusion-video-web/lib/api/agent-config.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AgentSkillImportReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentConversationService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/controller/ai/AgentConfigurationControllerSkillImportTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillDirectoryTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStoreTransactionTests.java

</details>



## Purpose and Scope
This page details the implementation of AgentScope extension mechanisms within `ai-fusion-video`, covering the agent workspace persistence layer (`AgentWorkspaceBaseStore`), the skill repository service (`AgentUserSkillService`), bulk package import verification (`AgentSkillImportService`), Model Context Protocol (MCP) server integration (`AgentMcpServerService`), and the corresponding Next.js administration settings UI.

---

## 1. Agent Workspace Base Store & Filesystem Persistence
The agent durable execution harness interacts with a remote filesystem abstraction provided by AgentScope. In `ai-fusion-video`, this is backed by `AgentWorkspaceBaseStore`, which implements the AgentScope `BaseStore` interface (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java:23-88]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentWorkspaceStorageRequest"] --> B["AgentWorkspaceBaseStore"]
    end
    subgraph "CodeEntitySpace"
        B --> C["AgentWorkspaceEntryMapper"]
        B --> D["AgentWorkspacePayloadService"]
        C --> E["afv_agent_workspace_entry"]
        D --> F["WorkspacePayloadStore"]
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for Workspace Base Store.*

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java:21-88]()`

### Implementation Details
- **Namespace Routing**: Namespaces map to user or agent specific partitions, such as user skill directories (`[ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillServiceTests.java:56-57]()`).
- **SHA-256 Hashing**: `AgentWorkspaceBaseStore` computes SHA-256 hashes of namespace keys and item keys to index entries efficiently in MySQL via `AgentWorkspaceEntryMapper` (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java:62-67]()`).
- **Optimistic Concurrency**: `putIfVersion` enables version-guarded writes to prevent race conditions during concurrent agent tool execution (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java:47-53]()`).

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java:23-162]()`

---

## 2. Agent Skill Repository & SKILL.md Format
User-defined and classpath skills provide agents with structural execution guidelines. Skills are authored in Markdown with YAML frontmatter following the `SKILL.md` standard.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SkillMarkdownDocument"] --> B["AgentUserSkillService"]
    end
    subgraph "CodeEntitySpace"
        B --> C["MarkdownSkillParser"]
        B --> D["SkillUtil"]
        B --> E["AgentWorkspaceBaseStore"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Skill Processing and Parsing Pipeline.*

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java:33-70]()`

### Core Capabilities
- **Validation Rules**: `AgentUserSkillService` enforces a maximum description length of 1024 characters, content limits up to 256 KB, and a cap of 64 skills per user (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java:37-40]()`).
- **Metadata Management**: Beside `SKILL.md`, display names are persisted using auxiliary `.fusion-skill.json` metadata files inside the workspace directory (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java:41-41]()`).
- **Caching**: The skill catalog is cached using Spring Cache (`@Cacheable(value = "agentUserSkillCatalog", key = "#userId")`), evicted upon save or delete operations (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java:72-91]()`).

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java:33-149]()`

---

## 3. Agent Skill Import & Validation Service
The `AgentSkillImportService` enables importing multiple skills packaged in ZIP archives or folder trees (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java:38-73]()`).

### Preview and Execution Flow
1. **Inspection**: Traverses uploaded files, checks path lengths, verifies package size constraints (30MB limit), and parses YAML frontmatter in `SKILL.md` (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java:42-43]()`).
2. **Candidate Mapping**: Returns an `ImportPreview` object containing validation status, warnings, errors, and recommended actions (`CREATE`, `REPLACE`, `SKIP`) (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java:55-73]()`).
3. **Execution**: Validates user selections against limits and replaces or creates skill directories transactionally (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java:75-162]()`).

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java:38-162]()`, `[ai-fusion-video/src/test/java/com/stonewu/fusion/controller/ai/AgentConfigurationControllerSkillImportTests.java:44-90]()`

---

## 4. MCP Server Registry & Runtime Integration
Model Context Protocol (MCP) servers allow agents to dynamically invoke remote tools over HTTP or Server-Sent Events (SSE).

- **`AgentMcpServerService`**: Manages entity persistence, connection configurations, header injection, and query parameters for remote MCP providers (`[ai-fusion-video-web/lib/api/agent-config.ts:126-141]()`).
- **Runtime Registry**: `AgentUserMcpRuntimeRegistry` coordinates active server runtimes and exposes discovered tools to agent execution contexts (`[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java:18-18]()`).
- **Endpoints**: Exposed through `AgentConfigurationController` at `/api/ai/agent-config/mcp`, supporting server creation, deletion, and connection testing (`[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java:54-62]()`).

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java:50-63]()`, `[ai-fusion-video-web/lib/api/agent-config.ts:126-220]()`

---

## 5. Frontend Settings UI (Skills & MCP)
The Next.js settings panel under `/settings/agents` provides administrative and user interfaces for configuring skills and MCP servers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentsSettingsPage"] --> B["SkillsSection"]
        A --> C["McpServersSection"]
    end
    subgraph "CodeEntitySpace"
        B --> D["SkillImportDialog"]
        B --> E["agentConfigApi.saveSkill"]
        C --> F["agentConfigApi.saveMcpServer"]
        E --> G["AgentConfigurationController"]
        F --> G
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: Frontend Settings UI Interaction with Backend Controllers.*

Sources: `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills-section.tsx:31-108]()`, `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/mcp-servers-section.tsx:95-203]()`

### Components
- **`SkillsSection`**: Lists user skills, supports inline editing, deletion, and triggers the `SkillImportDialog` for batch archive uploads (`[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills-section.tsx:31-151]()`, `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills/skill-import-dialog.tsx:62-115]()`).
- **`McpServersSection`**: Manages transport options (`http` vs `sse`), timeout configuration, custom HTTP headers, query parameters, and manual connection testing (`[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/mcp-servers-section.tsx:40-171]()`).
- **`agentConfigApi`**: Axios client wrapper managing API endpoints for workspaces, skills, imports, and MCP registries (`[ai-fusion-video-web/lib/api/agent-config.ts:154-220]()`).

Sources: `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills-section.tsx:31-223]()`, `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/mcp-servers-section.tsx:95-362]()`, `[ai-fusion-video-web/lib/api/agent-config.ts:1-220]()`

---

# Page: Pipeline & Assistant APIs (SSE)

# Pipeline & Assistant APIs (SSE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/lib/api/ai-pipeline.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/common/GlobalExceptionHandler.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiChatStreamRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/PipelineRunStatusRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/RunningPipelineRunRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AiStreamRedisService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventOutboxPublisher.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunQueryService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunRedisSignalService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/PipelineCursorParser.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/model/RunCursor.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/controller/ai/AiPipelineSseControllerTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentOutboxMultiInstanceIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentReplayLiveIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentRunQueryServiceTests.java

</details>



## Purpose and Scope
This section covers the technical implementation of the durable AI pipeline and assistant APIs within the `ai-fusion-video` backend and frontend. It details the REST/SSE endpoints exposed by `AiPipelineController`, the real-time Server-Sent Events (SSE) streaming infrastructure powered by Redis (`AiStreamRedisService`, `AgentRunRedisSignalService`, and `AgentEventOutboxPublisher`), durable run cursors (`RunCursor`, `PipelineCursorParser`), event projection (`AgentRunQueryService`), and status/resume/confirmation semantics.

---

## 1. Controller Endpoints & Request Lifecycle (`AiPipelineController`)

The `AiPipelineController` class is mapped to `/api/ai/pipeline` and acts as the entry point for durable, user-authorized AI agent pipeline executions, stream reconnections, cancellations, and tool confirmations `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:37-42]`.

### Core Endpoints
* **`POST /api/ai/pipeline/run`**: Validates conversation authorization (`AgentRunQueryService.authorizeConversationForStart`), initiates a new pipeline execution via `AgentScopePipelineRunService.stream()`, and maps emitted events to SSE data blocks `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:52-62]`.
* **`POST /api/ai/pipeline/continue`**: Resumes a failed or cancelled pipeline for a given `conversationId` `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:64-71]`.
* **`POST /api/ai/pipeline/cancel`**: Resolves an authorized target run by `runId` or `conversationId` and invokes `CancellationCoordinator.cancel()` `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:73-84]`.
* **`POST /api/ai/pipeline/confirm`**: Submits user approval or rejection decisions for pending tool calls through `AgentConfirmationService` `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:86-93]`.
* **`POST /api/ai/pipeline/confirm/expire`**: Manually forces expiration on elapsed tool confirmations `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:95-103]`.
* **`GET /api/ai/pipeline/reconnect`**: Reconnects an active or paused stream, parsing the resume cursor from query parameters or the `Last-Event-ID` header, replaying historical events, and switching to live tailing `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:105-123]`.
* **`GET /api/ai/pipeline/status`**: Queries the runtime status and current sequence of a run `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:125-133]`.
* **`GET /api/ai/pipeline/running`**: Lists all currently running pipelines for the authenticated user `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:135-141]`.

```mermaid
sequenceDiagram
    participant Client as "Next.js Frontend"
    participant Ctrl as "AiPipelineController"
    participant Query as "AgentRunQueryService"
    participant RunSvc as "AgentScopePipelineRunService"
    
    Client->>Ctrl: POST /api/ai/pipeline/run
    Ctrl->>Query: authorizeConversationForStart(conversationId, userId)
    Query-->>Ctrl: Authorized
    Ctrl->>RunSvc: stream(request, userId)
    RunSvc-->>Ctrl: Flux<AiChatStreamRespVO>
    Ctrl-->>Client: Flux<ServerSentEvent<AiChatStreamRespVO>> (text/event-stream)
```
Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:37-147`

---

## 2. SSE Streaming & Redis Signals

To guarantee durability and support multi-instance horizontal scaling, the backend separates MySQL durable event journaling from Redis real-time distribution.

### Redis Signal Architecture
* **`AiStreamRedisService`**: Manages Redis Streams (`fv:ai:stream:*`) and pub/sub channels for run wakeup hints (`fv:ai:run:wakeup:*`) and cancellation signals (`fv:ai:run:cancel:*`) `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AiStreamRedisService.java:46-51]`.
* **`AgentRunRedisSignalService`**: Wraps low-level Redis pub/sub operations, verifying sequence numbers and safe ASCII run identifiers before broadcasting wakeup events `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunRedisSignalService.java:13-77]`.
* **`AgentEventOutboxPublisher`**: Periodically or reactively claims committed outbox rows from MySQL (`agent_event`), publishes sequence numbers to Redis pub/sub channels, and marks rows as `PUBLISHED` `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventOutboxPublisher.java:26-119]`.

```mermaid
graph TD
    subgraph "Database Layer"
        J[AgentEventJournal] -->|Writes Committed Event| DB[(MySQL agent_event)]
    end
    subgraph "Publisher Layer"
        DB -->|Pending Outbox Rows| OP[AgentEventOutboxPublisher]
        OP -->|Claim & Publish| RS[AgentRunRedisSignalService]
    end
    subgraph "Distribution Layer"
        RS -->|Pub/Sub Channel| RC[Redis Pub/Sub fv:ai:run:wakeup]
        RC -->|Wakeup Hint sequence| Client[SSE Reconnect / Live Stream Bridge]
    end
```
Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AiStreamRedisService.java:41-143`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunRedisSignalService.java:13-77`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentEventOutboxPublisher.java:26-119`

---

## 3. Run Cursors, Replay, and Projection

When a client reconnects via `GET /api/ai/pipeline/reconnect`, the backend coordinates historical journal replay with live tailing `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:105-123]`.

### Key Components
* **`PipelineCursorParser`**: Parses and validates `afterSequence` query parameters and `Last-Event-ID` HTTP headers into a unified `RunCursor` object, preventing conflicting inputs `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:116-117]`.
* **`AgentRunReplayService`**: Fetches historical committed events from MySQL starting from `afterSequence` and transitions seamlessly into live Redis wakeup signals (`replayThenLive`) `[ai-fusion-video/src/main/java/com/stonewu/fusion/integration/AgentReplayLiveIT.java:117-123]`.
* **`AgentRunQueryService`**: Projects raw database events and journal deltas into structured API wire format objects (`AiChatStreamRespVO`) `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunQueryService.java:36-121]`.

```mermaid
sequenceDiagram
    participant Client as "Next.js Frontend"
    participant Ctrl as "AiPipelineController"
    participant Parser as "PipelineCursorParser"
    participant Replay as "AgentRunReplayService"
    participant Query as "AgentRunQueryService"

    Client->>Ctrl: GET /api/ai/pipeline/reconnect (Last-Event-ID: run-1:7)
    Ctrl->>Parser: parse("run-1", null, "run-1:7")
    Parser-->>Ctrl: RunCursor(runId="run-1", afterSequence=7)
    Ctrl->>Replay: replayThenLive("run-1", 7)
    Replay-->>Ctrl: Flux<CommittedAgentEvent>
    Ctrl->>Query: project(run, event)
    Query-->>Ctrl: AiChatStreamRespVO
    Ctrl-->>Client: SSE stream (id: run-1:8, event: pipeline-event, data: ...)
```
Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:105-123`, `ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunQueryService.java:36-121`, `ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentReplayLiveIT.java:117-123`

---

## 4. Status, Resume, and Tool Confirmation Semantics

Pipeline executions can enter waiting states—specifically when encountering tool calls requiring human-in-the-loop validation (`USER_CONFIRMATION_REQUIRED`) `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiChatStreamRespVO.java:93-97]`.

### Semantics & State Flow
* **Status Query (`PipelineRunStatusRespVO`)**: Reports whether a run is `RUNNING`, `WAITING_CONFIRMATION`, `COMPLETED`, `FAILED`, or `CANCELLED` `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/PipelineRunStatusRespVO.java]`.
* **Tool Confirmation (`ToolConfirmationReqVO`)**: When tools require approval, the run pauses until `AiPipelineController.confirm()` processes user decisions `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:86-93]`.
* **Expiration Handling**: `AgentConfirmationExpiryCoordinator` tracks timeouts on pending tool confirmations, automatically expiring un-responded actions when thresholds are crossed `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:95-103]`.
* **Frontend Handling (`ai-pipeline.ts`)**: The Next.js client parses incoming SSE chunks, verifies schema version `1`, validates event IDs in the format `runId:sequence`, and manages stream reconnection loops `[ai-fusion-video-web/lib/api/ai-pipeline.ts:46-224]`.

Sources: `ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiPipelineController.java:86-133`, `ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiChatStreamRespVO.java:93-107`, `ai-fusion-video-web/lib/api/ai-pipeline.ts:46-224`

---

# Page: Media Generation Pipeline

# Media Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/components/dashboard/generation-workbench.tsx
- ai-fusion-video-web/components/dashboard/generation/generation-history.tsx
- ai-fusion-video-web/lib/api/task-stream.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/task/TaskStreamController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/generation/ImageTask.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/generation/VideoTask.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/image/consumer/ImageGenerationConsumer.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/video/consumer/VideoGenerationConsumer.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/MediaStorageService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/StorageStrategy.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/strategy/LocalStorageStrategy.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/strategy/S3StorageStrategy.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/storyboard/VideoComposeService.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/generation/video/consumer/VideoGenerationConsumerTests.java

</details>



The Media Generation Pipeline is a decoupled, asynchronous system built on Redis queues that handles the lifecycle of image and video creation. It abstracts various AI provider SDKs into a unified strategy-based execution model, supports both synchronous tool calls and long-running background tasks, manages robust media storage backends, and integrates FFmpeg for timeline-based video composition alongside SSE task-stream endpoints for real-time frontend feedback.

## Pipeline Architecture

The pipeline follows a Producer-Consumer pattern. Tasks are submitted to specific Redis queues based on the model type, and specialized consumers dispatch these tasks to appropriate generation strategies.

### System Flow Diagram

"Generation Workflow"
```mermaid
graph TD
    subgraph "Producer Space"
        A["Agent Tools / Controller"] -- "submitTask()" --> B["ImageGenerationConsumer"]
        A2["Agent Tools / Controller"] -- "submitTask()" --> B2["VideoGenerationConsumer"]
    end

    subgraph "Queue Space (Redis)"
        B -- "LPUSH" --> C[("image_generation:model:{id}")]
        B2 -- "LPUSH" --> D[("video_generation:model:{id}")]
    end

    subgraph "Consumer Space (Worker Threads)"
        E["Scheduled consume()"] -- "acquireAndPop()" --> C
        F["Scheduled consume()"] -- "acquireAndPop()" --> D
        E -- "dispatchTask()" --> G["ImageGenerationStrategyRouter"]
        F -- "dispatchTask()" --> H["VideoGenerationStrategyRouter"]
    end

    subgraph "Strategy Implementation"
        G --> G1["OpenAiImageStrategy"]
        G --> G2["DashScopeImageStrategy"]
        H --> H1["DashScopeVideoStrategy"]
        H --> H2["VolcengineVideoStrategy"]
    end

    G1 -- "HTTP/SDK Call" --> I["AI Provider API"]
    I -- "Polling/Callback" --> J["MediaStorageService"]
    J -- "URL" --> K["Database afv_image_item / afv_video_item"]
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/image/consumer/ImageGenerationConsumer.java:40-98](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/MediaStorageService.java:45-60]()

## Task Entities (`ImageTask` & `VideoTask`)

Task metadata and progress are tracked via MyBatis-Plus persistent entities mapped to database tables with JSON/JSONB support.

*   `ImageTask`: Defined in `com.stonewu.fusion.entity.generation.ImageTask` (`[ai-fusion-video/src/main/java/com/stonewu/fusion/entity/generation/ImageTask.java:18-94]()`). It stores user/project identifiers, prompts, resolution, aspect ratio, model references, workflow version IDs, and JSON-serialized reference image URLs (`refImageUrls`).
*   `VideoTask`: Defined in `com.stonewu.fusion.entity.generation.VideoTask` (`[ai-fusion-video/src/main/java/com/stonewu/fusion/entity/generation/VideoTask.java:18-119]()`). It captures text-to-video or image-to-video modes, first/last frame reference URLs (`firstFrameImageUrl`, `lastFrameImageUrl`), reference video/audio URLs, duration, camera settings, seed, and success counters.

### Entity Association Diagram

"Task and Storage Entities"
```mermaid
classDiagram
    class ImageTask {
        +Long id
        +String taskId
        +Long userId
        +String prompt
        +String refImageUrls
        +Integer status
    }
    class VideoTask {
        +Long id
        +String taskId
        +Long userId
        +String prompt
        +String generateMode
        +String firstFrameImageUrl
        +Integer status
    }
    class MediaStorageService {
        +downloadAndStore(String, String) String
        +storeBytes(byte[], String, String) String
        +storeFile(Path, String, String) String
    }
    class StorageStrategy {
        <<interface>>
        +getType() String
        +store(String, String, StorageConfig) String
    }
    
    ImageTask --> MediaStorageService : results stored via
    VideoTask --> MediaStorageService : results stored via
    MediaStorageService --> StorageStrategy : delegates to
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/generation/ImageTask.java:18-94](), [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/generation/VideoTask.java:18-119](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/MediaStorageService.java:20-60]()

## Task Submission & Queue Management

Tasks are managed by `ImageGenerationConsumer` and `VideoGenerationConsumer`. Each model can have its own dedicated Redis queue to manage concurrency limits and resource prioritization.

| Entity | Role | Key Method |
| :--- | :--- | :--- |
| `RedisTaskQueue` | Infrastructure layer for Redis task listing and atomic pop operations. | `push()`, `acquireAndPop()`, `markComplete()` |
| `ImageTask` / `VideoTask` | Database entities recording overall task specs and error states. | `setStatus()`, `setTaskId()` |
| `ImageItem` / `VideoItem` | Individual media generation results inside a task batch (e.g., generating multiple items at once). | `setPlatformTaskId()`, `setUrl()` |

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/image/consumer/ImageGenerationConsumer.java:40-100]()

## Async Polling and Result Handling

For providers lacking webhooks, the pipeline implements polling mechanisms within workers or strategy classes:
1.  **Submit**: The strategy calls the provider API and returns a `platformTaskId` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/image/consumer/ImageGenerationConsumer.java:142-162]().
2.  **Wait/Poll**:
    *   **Synchronous Wait**: Used for agent tools via `submitAndWait`, blocking the calling thread while polling database entity status [ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/image/consumer/ImageGenerationConsumer.java:112-140]().
    *   **Asynchronous Polling**: Workers run background scheduled tasks checking remote completion states.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/image/consumer/ImageGenerationConsumer.java:112-162]()

## Video Composition with FFmpeg (`VideoComposeService`)

The `VideoComposeService` (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/storyboard/VideoComposeService.java:53-101]()`) assembles sequence episode videos from individual shot video clips ordered by `sortOrder`.

*   **Process Flow**:
    1. Collects all shot video URLs for an episode (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/storyboard/VideoComposeService.java:128-134]()`).
    2. Downloads and stores temporary files in a secure temp directory.
    3. Invokes `ffmpeg` zero-transcoding concatenation (`demuxer`), falling back to `filter_complex` re-encoding if resolutions or codecs mismatch.
    4. Persists the final output via `MediaStorageService` and updates `StoryboardEpisode` compose status (`STATUS_DONE` / `STATUS_FAILED`) (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/storyboard/VideoComposeService.java:136-165]()`).

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storyboard/VideoComposeService.java:53-165]()

## Media Storage Layer (`MediaStorageService`)

The storage subsystem abstracts file persistence behind the `StorageStrategy` interface (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/StorageStrategy.java:12-50]()`).

*   `LocalStorageStrategy`: Downloads files to local disk (`./data/media` by default) and serves them through Spring MVC static resource mappings under `/media/` (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/strategy/LocalStorageStrategy.java:27-74]()`).
*   `S3StorageStrategy`: Implements AWS S3 SDK v2 integration supporting streaming uploads for large assets and bucket storage keys (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/strategy/S3StorageStrategy.java:32-93]()`).
*   `MediaStorageService`: Acts as a facade that resolves the active storage backend dynamically based on `StorageConfigService` settings (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/MediaStorageService.java:20-60]`).

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/StorageStrategy.java:12-50](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/strategy/LocalStorageStrategy.java:27-74](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/strategy/S3StorageStrategy.java:32-93](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/MediaStorageService.java:20-60]()

## Task Stream Endpoints & Frontend Reconnection

Real-time progress reporting and task status recovery are exposed via `TaskStreamController` (`[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/task/TaskStreamController.java:22-50]()`).

*   `/api/task-stream/reconnect`: Establishes an SSE (`text/event-stream`) connection to resume delivery of generation and composition events after page reloads (`[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/task/TaskStreamController.java:33-36]()`).
*   `/api/task-stream/status`: Returns current execution status strings (`[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/task/TaskStreamController.java:38-42]()`).
*   `/api/task-stream/running`: Lists active running tasks for the authenticated user (`[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/task/TaskStreamController.java:44-50]()`).
*   Frontend clients connect via `reconnectTaskStream` in `ai-fusion-video-web/lib/api/task-stream.ts` (`[ai-fusion-video-web/lib/api/task-stream.ts:50-99]()`).

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/task/TaskStreamController.java:22-50](), [ai-fusion-video-web/lib/api/task-stream.ts:50-99]()

---

# Page: Storage Layer

# Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/components/ui/safe-image.tsx
- ai-fusion-video-web/lib/api/task-stream.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/task/TaskStreamController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/MediaStorageService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/StorageStrategy.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/strategy/LocalStorageStrategy.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/strategy/S3StorageStrategy.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/storyboard/VideoComposeService.java
- ai-fusion-video/src/main/resources/db/migration/README.md

</details>



## Purpose and Scope
The Storage Layer provides the `MediaStorageService` facade and the `StorageStrategy` interface abstraction for managing media assets (images, videos, and generated binary payloads) across local disks and S3-compatible cloud backends. It handles storage configuration resolution, media URL resolution, byte streaming, and file persistence.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/MediaStorageService.java:14-23](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/StorageStrategy.java:7-12]()

## Architecture Overview & Strategy Dispatch
The system employs the Strategy Pattern. `MediaStorageService` coordinates with `StorageConfigService` to inspect the default configuration and delegates persistence to either `LocalStorageStrategy` or `S3StorageStrategy`.

**Storage Strategy Resolution Flow**
```mermaid
graph TD
    MSS["MediaStorageService"] -->|"getDefaultConfig()"| SCS["StorageConfigService"]
    SCS -.->|"resolves config"| SC[("StorageConfig")]
    MSS -->|"resolveStrategy(config)"| SS["StorageStrategy"]
    SS -->|"implementation"| LS["LocalStorageStrategy"]
    SS -->|"implementation"| S3S["S3StorageStrategy"]
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/MediaStorageService.java:23-60](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/StorageStrategy.java:12-50]()

## Core Components & Implementations

### MediaStorageService
`MediaStorageService` serves as the primary facade for downloading remote URLs (`downloadAndStore`), writing raw byte payloads (`storeBytes`), and persisting local files (`storeFile`). If a URL is already a local media route starting with `/media/`, it bypasses processing.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/MediaStorageService.java:23-95]()

### StorageStrategy Interface
The `StorageStrategy` interface defines standard persistence operations across different storage providers:
* `getType()`: returns strategy type identifier (`local` or `s3`).
* `store(String remoteUrl, String subDir, StorageConfig config)`: downloads a remote resource and persists it.
* `storeBytes(byte[] data, String subDir, String extension, StorageConfig config)`: saves raw byte arrays.
* `storeFile(Path filePath, String subDir, String extension, StorageConfig config)`: persists a local file path.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/StorageStrategy.java:12-50]()

### LocalStorageStrategy & S3StorageStrategy
* `LocalStorageStrategy`: Downloads or writes assets into a configurable base path (defaulting to `./data/media`) and exposes them via Spring MVC static resource handlers under `/media/**`.
* `S3StorageStrategy`: Backed by AWS S3 SDK v2, supports chunked/streamed uploads for large payloads exceeding threshold limits, multipart object requests, and S3 public URL generation.

**Storage Concrete Classes**
```mermaid
classDiagram
    class StorageStrategy {
        <<interface>>
        +String getType()
        +String store(String remoteUrl, String subDir, StorageConfig config)
        +String storeBytes(byte[] data, String subDir, String extension, StorageConfig config)
        +String storeFile(Path filePath, String subDir, String extension, StorageConfig config)
    }

    class LocalStorageStrategy {
        +String getType()
        +String store(...)
        +String storeBytes(...)
        +String storeFile(...)
        -String resolveBasePath(StorageConfig config)
    }

    class S3StorageStrategy {
        +String getType()
        +String store(...)
        +String storeBytes(...)
        +String storeFile(...)
        -void uploadBytes(...)
    }

    StorageStrategy <|.. LocalStorageStrategy
    StorageStrategy <|.. S3StorageStrategy
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/strategy/LocalStorageStrategy.java:27-152](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storage/strategy/S3StorageStrategy.java:32-159]()

## Media URL Resolution & Frontend Integration
Local assets use the `/media/` prefix convention. On the frontend, components like `SafeImage` handle fallback rendering and error states when media fails to load or is null.

Sources: [ai-fusion-video-web/components/ui/safe-image.tsx:10-75](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/storyboard/VideoComposeService.java:57-60]()

---

# Page: Database Schema & Migrations

# Database Schema & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java
- ai-fusion-video/src/main/resources/db/migration/B1.1.0.0.8__baseline_1.0.0.sql
- ai-fusion-video/src/main/resources/db/migration/V1.0.2.1.1__api_config_app_secret_to_text.sql
- ai-fusion-video/src/main/resources/db/migration/V1.0.3.0.1__api_config_proxy_settings.sql
- ai-fusion-video/src/main/resources/db/migration/V1.0.6.1.5__agent_run_and_event.sql
- ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql
- ai-fusion-video/src/main/resources/db/migration/V1__init_mysql.sql
- ai-fusion-video/src/test/java/com/stonewu/fusion/database/FlywayMigrationNamingTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentPersistenceMigrationIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/asset/AssetServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/project/ProjectServiceTests.java

</details>



This page documents the MySQL database architecture for the AI Fusion Video (AFV) platform. The system utilizes **MySQL 8.0+** as its primary relational store, managed via **MyBatis Plus** for ORM operations and **Flyway** for versioned schema migrations, including durable agent execution journals and ComfyUI workflow versioning.

---

## Database Overview & Configuration

The backend connects to MySQL using Spring Boot DataSource configurations. MyBatis Plus is configured to handle entity mapping, automatic `create_time`/`update_time` filling, and logical deletion via the `deleted` column.

### MyBatis Plus Integration
- **Mapper Location**: Mappers are defined under `com.stonewu.fusion.mapper.*`.
- **Entity Location**: Domain objects reside under `com.stonewu.fusion.entity.*`.
- **Logical Deletion**: Tables include a `deleted` (`tinyint`) or bit flag, which MyBatis Plus respects during query and delete operations [ai-fusion-video/src/main/resources/db/migration/V1__init_mysql.sql:19]().
- **Caching**: Services such as `ProjectService` utilize Spring Cache (`@Cacheable`, `@CacheEvict`) to reduce database overhead for frequently accessed project metadata [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:66-71]().

Sources: [ai-fusion-video/src/main/resources/db/migration/V1__init_mysql.sql:19](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:66-71]()

---

## Flyway Migration Architecture & Naming Conventions

Flyway manages database migrations stored in `src/main/resources/db/migration/`. To guarantee consistent schema evolution across environments, migration scripts adhere to strict versioning and naming rules enforced by `FlywayMigrationNamingTests`.

### Naming Conventions & Prefixes
- **Legacy Migrations**: Early baseline and incremental scripts use the `V1__[description].sql` or early version formats (e.g., `V1__init_mysql.sql`, `V1.0.6.1.5__agent_run_and_event.sql`) [ai-fusion-video/src/test/java/com/stonewu/fusion/database/FlywayMigrationNamingTests.java:32-47]().
- **Product-Versioned Migrations**: Standard incremental migrations follow the regex pattern `V1.([0-9]+).([0-9]+).([0-9]+).([0-9]+)__[a-z0-9]+(?:_[a-z0-9]+)*\.sql`, mapping directly to major, minor, patch, and sequence numbers [ai-fusion-video/src/test/java/com/stonewu/fusion/database/FlywayMigrationNamingTests.java:26-28]().
- **Baseline Snapshots**: Baseline files follow the prefix `B`, e.g., `B1.1.0.0.8__baseline_1.0.0.sql`, representing a clean schema snapshot for fast-forward initialization [ai-fusion-video/src/test/java/com/stonewu/fusion/database/FlywayMigrationNamingTests.java:29-30]().

### Migration Version Enforcement
`FlywayMigrationNamingTests` validates that legacy migrations are immutable, version sequences are continuous per product version, and baseline versions match an existing `V` migration [ai-fusion-video/src/test/java/com/stonewu/fusion/database/FlywayMigrationNamingTests.java:68-137]().

Sources: [ai-fusion-video/src/test/java/com/stonewu/fusion/database/FlywayMigrationNamingTests.java:24-137]()

---

## Core Entity Relationships

The system maintains a hierarchical content structure spanning projects, scripts, storyboards, and assets.

### Content Hierarchy & Entity Mapping
This diagram bridges the Natural Language Space (User Concepts) to the Code Entity Space (Database Tables).

Title: "ContentDomainEntityMapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserProject[""Sci-Fi Project""]
        UserScript[""Episode Script""]
        UserStoryboard[""Storyboard & Scenes""]
        UserAsset[""Character Asset""]
    end

    subgraph "CodeEntitySpace"
        ProjectTable[""afv_project""]
        ScriptTable[""afv_script""]
        EpisodeTable[""afv_script_episode""]
        StoryboardTable[""afv_storyboard""]
        AssetTable[""afv_asset""]
        AssetItemTable[""afv_asset_item""]
    end

    UserProject --> ProjectTable
    UserScript --> ScriptTable
    UserStoryboard --> StoryboardTable
    UserAsset --> AssetTable

    ProjectTable -->|"1:N"| ScriptTable
    ScriptTable -->|"1:N"| EpisodeTable
    ProjectTable -->|"1:N"| StoryboardTable
    ProjectTable -->|"1:N"| AssetTable
    AssetTable -->|"1:N"| AssetItemTable
```
Sources: [ai-fusion-video/src/main/resources/db/migration/V1__init_mysql.sql:1-108](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:46-125]()

---

## Agent Run, Event & Durable Runtime Tables

Introduced in migration `V1.0.6.1.5__agent_run_and_event.sql`, the durable AgentScope V2 runtime relies on dedicated journaling and coordination tables.

### Durable Execution Schema
- **`afv_agent_run`**: Tracks execution state, leasing (`lease_until`), cancellation workflows (`cancel_next_attempt_at`), deadlines (`deadline_at`), and parent-tool relationships [ai-fusion-video/src/main/resources/db/migration/V1.0.6.1.5__agent_run_and_event.sql:64-146]().
- **`afv_agent_event`**: Immutable committed event journal with sequence numbers per run, supporting SSE publication outbox states (`publish_status`, `next_publish_attempt_at`) [ai-fusion-video/src/main/resources/db/migration/B1.1.0.0.8__baseline_1.0.0.sql:46-80]().
- **`afv_agent_model_call_usage`**: Tracks downstream LLM token usage and settlement status.
- **`afv_agent_message`**: Enforces strict ordering per conversation via `uk_agent_message_conv_order` and projection keys [ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentPersistenceMigrationIT.java:80-86]().

### Agent Event Persistence Data Flow
This diagram maps runtime event production to database persistence and outbox publishing.

Title: "AgentEventPersistenceFlow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AgentExecution[""Agent Run Execution""]
        ModelCall[""LLM Model Call""]
    end

    subgraph "CodeEntitySpace"
        AgentRunTable[""afv_agent_run""]
        AgentEventTable[""afv_agent_event""]
        AgentMessageTable[""afv_agent_message""]
        UsageTable[""afv_agent_model_call_usage""]
    end

    AgentExecution -->|"Updates Run State"| AgentRunTable
    AgentExecution -->|"Appends Event"| AgentEventTable
    AgentExecution -->|"Projects Message"| AgentMessageTable
    ModelCall -->|"Records Usage"| UsageTable
```
Sources: [ai-fusion-video/src/main/resources/db/migration/V1.0.6.1.5__agent_run_and_event.sql:64-146](), [ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentPersistenceMigrationIT.java:64-142]()

---

## ComfyUI Workflow Integration Tables

Added in migration `V1.1.1.0.0__comfyui_workflow_support.sql`, ComfyUI workflows support immutable versioning, validation gates, and execution bindings [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-54]().

### Schema Definitions
- **`afv_comfyui_workflow`**: Defines workflow definitions tied to an `api_config_id`, maintaining an active version pointer (`active_version_id`) [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-18]().
- **`afv_comfyui_workflow_version`**: Stores JSON representations (`ui_workflow_json`, `api_workflow_json`), input/output bindings, validation status, and execution hashes [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:20-42]().
- **Foreign Key Bindings**: Alters `afv_ai_model`, `afv_image_task`, and `afv_video_task` to reference `workflow_version_id` [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:44-54]().

Sources: [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-54]()

---

## Data Constraints, Multi-Tenancy & System Initialization

### Multi-Tenancy & Access Control
`ProjectService` and `AssetService` enforce access control based on `owner_type` (1 for Personal, 2 for Team) and team membership lookup via `TeamService` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:50-125](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java:122-144]().

### Cascading Deletions
To preserve clean media asset storage, deletion orchestration is managed programmatically at the Service layer rather than relying on database `ON DELETE CASCADE` constraints.

### System Initialization
Migration `V1.0.5.0.1__init_default_team_and_register_config.sql` seeds the initial administrator team and system registration defaults upon bootstrap.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:50-125](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java:122-144]()

---

# Page: Backend Testing & Build Contracts

# Backend Testing & Build Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/GeminiAiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunMaintenanceScheduler.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentRunReconciliationService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/DefaultRunExecutionSupervisor.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/PlatformSubAgentRunService.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaApiContractTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaDependencyContractTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/build/ArkJacksonCompatibilityTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentOwnedJournalTakeoverIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/PlatformSubAgentRunServiceIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProviderTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/GeminiAiProviderTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/RunExecutionSupervisorTests.java

</details>



## Purpose & Scope

This page documents the backend testing strategy, build contracts, and verification suites for the 融光 (AI Fusion Video) Spring Boot backend. The testing architecture ensures strict adherence to official AgentScope GA (General Availability) dependencies, prevents regression in Jackson serialization across third-party SDKs (such as Volcengine Ark), validates API contracts, and executes database-backed integration tests via Testcontainers.

---

## 1. Build Contracts & Dependency Validation

The build system enforces strict dependency boundaries to prevent unstable RC/SNAPSHOT builds, unauthorized spring-boot starters, or conflicting JSON schema generator versions. These rules are codified as automated build tests in `AgentScopeGaDependencyContractTests` and `ArkJacksonCompatibilityTests`.

### Pom.xml Dependency Constraints

`AgentScopeGaDependencyContractTests` parses the project `pom.xml` via DOM APIs to guarantee that:
- The exact AgentScope version (`2.0.0`) is declared as a property [ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaDependencyContractTests.java:52-54]().
- Official Victools JSON schema generator BOM (`jsonschema-generator-bom` version `4.38.0`) is imported [ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaDependencyContractTests.java:73-85]().
- Forbidden artifacts such as `agentscope-spring-boot-starter`, `agentscope-extensions-session-mysql`, RC tags, or legacy core modules are absent [ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaDependencyContractTests.java:56-60]().
- The exact list of expected AgentScope GA modules is present [ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaDependencyContractTests.java:35-43]().

```mermaid
graph TD
    sub5["pom.xml"] -->|Parsed by DOM| test5["AgentScopeGaDependencyContractTests"]
    test5 -->|Asserts Version| v["<agentscope.version>2.0.0</agentscope.version>"]
    test5 -->|Forbids| f["agentscope-spring-boot-starter / RC / SNAPSHOT"]
    test5 -->|Validates BOM| b["jsonschema-generator-bom:4.38.0"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaDependencyContractTests.java:26-101]()*

### Jackson Serialization Compatibility

Third-party AI client SDKs frequently rely on customized Jackson annotations or builders. `ArkJacksonCompatibilityTests` ensures that Volcengine Ark runtime request builders (such as `GenerateImagesRequest`) serialize correctly with standard Jackson `ObjectMapper` instances without throwing mapping exceptions or dropping builder attributes [ai-fusion-video/src/test/java/com/stonewu/fusion/build/ArkJacksonCompatibilityTests.java:10-33]().

```mermaid
graph TD
    req["GenerateImagesRequest.builder()"] -->|Writes JSON| om["ObjectMapper"]
    om -->|Reads Tree| json["JsonNode"]
    json -->|Asserts Fields| test6["ArkJacksonCompatibilityTests"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [ai-fusion-video/src/test/java/com/stonewu/fusion/build/ArkJacksonCompatibilityTests.java:10-33]()*

---

## 2. AgentScope GA API Contract Verification

To safeguard against breaking changes when interfacing with AgentScope v2 GA APIs, `AgentScopeGaApiContractTests` validates core runtime classes, message types, and builder contracts.

### Key API Validations

1. **`RuntimeContext`**: Verifies typed value retention, string label lookups, and null-update removal semantics [ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaApiContractTests.java:39-59]().
2. **Chat Model & Harness Integration**: Tests mock chat models (`EchoModel`) with reactive `StepVerifier` streams and initializes `HarnessAgent` instances with disabled memory/filesystem tools [ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaApiContractTests.java:62-92]().
3. **Strongly Typed Media Blocks**: Asserts that `ImageBlock`, `AudioBlock` (Base64 source), and `VideoBlock` (URL source, FPS, max frames) maintain exact metadata properties inside `Msg` structures [ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaApiContractTests.java:95-134]().
4. **Message Roles**: Confirms correct construction and role assignment for `UserMessage` and `AssistantMessage` [ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaApiContractTests.java:137-157]().

Sources: [ai-fusion-video/src/test/java/com/stonewu/fusion/build/AgentScopeGaApiContractTests.java:36-157]()

---

## 3. Integration Tests & Testcontainers Suite

Integration tests (`*IT`) validate database operations, multi-node leader takeovers, and sub-agent run lifecycles using Testcontainers to spin up isolated MySQL containers (`mysql:8.4.6`).

### Sub-Agent Run & Journal Takeover Tests

- **`PlatformSubAgentRunServiceIT`**: Boots the Spring Boot application context (`SpringBootTest`), overrides datasource properties to point to the test container, mocks `RunExecutionSupervisor`, and asserts idempotent child run creation and state transitions [ai-fusion-video/src/test/java/com/stonewu/fusion/integration/PlatformSubAgentRunServiceIT.java:72-148]().
- **`AgentOwnedJournalTakeoverIT`**: Tests node fencing and waiting-state confirmation handovers [ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentOwnedJournalTakeoverIT.java:54-160](). It verifies that an old owner node (`node-a`) cannot append events or terminate runs after a newer owner (`node-b`) takes over a waiting confirmation checkpoint.

```mermaid
graph TD
    sub1["MySQLContainer (mysql:8.4.6)"] -->|Provides DB| it1["PlatformSubAgentRunServiceIT"]
    sub1 -->|Provides DB| it2["AgentOwnedJournalTakeoverIT"]
    it1 -->|Tests| subSvc["PlatformSubAgentRunService"]
    it2 -->|Tests| jTakeover["MySqlAgentEventJournal & WaitingStatePort"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [ai-fusion-video/src/test/java/com/stonewu/fusion/integration/PlatformSubAgentRunServiceIT.java:72-148](), [ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentOwnedJournalTakeoverIT.java:54-160]()*

---

## 4. AI Provider & Runtime Unit Tests

Unit tests validate individual AI provider implementations, request supervisors, and reconciliation logic.

### Provider Tests

- **`AnthropicAiProviderTests`**: Verifies that Anthropic client generation preserves proxy configurations (host, port, authentication), model names, and reasoning effort parameters mapped to output configurations [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProviderTests.java:19-125]().
- **`GeminiAiProviderTests`**: Validates Gemini chat model proxy binding, thinking level mappings (`ThinkingLevel`), tool choice routing (`ToolChoice.Required`, `ToolChoice.None`, `ToolChoice.Specific`), and parallel tool result ordering [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/GeminiAiProviderTests.java:31-144]().

### Runtime Supervisor & Reconciliation Tests

- **`RunExecutionSupervisorTests`**: Tests execution startup, event journaling, and cancellation interruption semantics [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/RunExecutionSupervisorTests.java:62-139]().
- **`AgentRunReconciliationService`**: Ensures expired owner leases are converged into failed states without re-executing runs [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/AgentRunReconciliationService.java:27-110]().

```mermaid
graph TD
    sub2["AnthropicAiProviderTests"] -->|Validates| ant["AnthropicChatModel"]
    sub3["GeminiAiProviderTests"] -->|Validates| gem["GeminiChatModel & Formatter"]
    sub4["RunExecutionSupervisorTests"] -->|Validates| sup["DefaultRunExecutionSupervisor"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/AnthropicAiProviderTests.java:19-125](), [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/GeminiAiProviderTests.java:31-144](), [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/run/RunExecutionSupervisorTests.java:62-139]()*

---

# Page: Core Domain: Projects, Scripts & Storyboards

# Core Domain: Projects, Scripts & Storyboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx)
- ai-fusion-video-web/app/(dashboard)/projects/page.tsx/projects/page.tsx)
- ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx
- ai-fusion-video-web/components/dashboard/image-input.tsx
- ai-fusion-video-web/components/dashboard/parse-script-dialog.tsx
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java
- ai-fusion-video/src/main/resources/db/migration/V1__init_mysql.sql
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/asset/AssetServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/project/ProjectServiceTests.java

</details>



This section covers the primary domain entities within the AI Fusion Video system. These entities form a hierarchical structure that guides the user from high-level project configuration to granular scene and shot management, ultimately resulting in generated media assets.

The core lifecycle follows a linear progression: **Project** (Setup) → **Script** (Writing/Parsing) → **Storyboard** (Visualizing/Generating) → **Asset** (Consistency/Management).

### Domain Hierarchy Overview

The following diagram illustrates the relationship between the primary domain objects and their corresponding database entities, bridging the natural language creative concepts with backend code and data structures.

**Domain Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P_NL["Video Project"]
        S_NL["Story Script"]
        SB_NL["Visual Storyboard"]
        A_NL["Characters & Scenes"]
    end

    subgraph "Code Entity Space"
        P_CE["ProjectEntity"]
        S_CE["ScriptAndScriptEpisode"]
        SB_CE["StoryboardAndStoryboardItem"]
        A_CE["AssetAndAssetItem"]
    end

    P_NL --> P_CE
    S_NL --> S_CE
    SB_NL --> SB_CE
    A_NL --> A_CE

    P_CE -- "1:N" --> S_CE
    S_CE -- "1:N" --> SB_CE
    P_CE -- "1:N" --> A_CE
```
**Sources:**
- [ai-fusion-video/src/main/resources/db/migration/V1__init_mysql.sql:130-310]()
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:127-148]()

---

### 3.1 Project Management

The `Project` is the top-level container for all creative work. It defines the global visual style, aspect ratio, and ownership scope (Personal or Team).

- **Core Service**: `ProjectService` handles project creation, workspace initialization, and access verification [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:46-126]().
- **Ownership & Multi-Tenancy**: Projects use an `ownerType` (1 for Personal, 2 for Team) and `ownerId` to govern permissions and scope [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:50-51]().
- **Visual Style**: Projects store `artStyle` presets and custom reference prompts to maintain generation consistency across shots [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx:107-115]().

For details, see [Project Management](#3.1).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:46-148]()
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx:107-115]()

---

### 3.2 Script Management

Scripts represent the textual foundation of the project, parsed and structured into episodes and scenes.

- **Structure**: A `Script` is linked to `ScriptEpisode` and `ScriptSceneItem` entities [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:13-15]().
- **AI Parsing**: The system utilizes AI parsing agents (`script_full_parse`) via pipeline tools to convert raw text into structured scene breakdowns [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx:176-191]().
- **Frontend Workspace**: The script editor and parse dialog components provide interactive text ingestion and structural inspection [ai-fusion-video-web/components/dashboard/parse-script-dialog.tsx:20-53]().

For details, see [Script Management](#3.2).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:13-15]()
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx:176-191]()
- [ai-fusion-video-web/components/dashboard/parse-script-dialog.tsx:20-53]()

---

### 3.3 Storyboard Management

Storyboards bridge textual scripts and media generation by organizing shots into visual frames.

- **Hierarchy**: Composed of `Storyboard`, `StoryboardEpisode`, `StoryboardScene`, and `StoryboardItem` entities [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:16-19]().
- **Frame References**: Supports first-frame and tail-frame references (`StoryboardFrameType`), prompt compilation, and batch generation [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx:15-69]().
- **Composition**: Handles table/card views, ref panels, and episode video composition workflows.

For details, see [Storyboard Management](#3.3).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:16-19]()
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx:15-69]()

---

### 3.4 Asset Management

Assets manage reusable elements such as characters, props, and scenes to preserve consistency across the project.

- **Entities**: Managed through `Asset` and `AssetItem` models via `AssetService` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java:29-87]().
- **Variations**: Supports multiple sub-item types (`initial`, `three_view`, `variant`) and image uploads/input components [ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx:84-88]().
- **Workbench**: Provides detailed asset sheets, generation workbenches, and team access filtering [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx:64-126]().

For details, see [Asset Management](#3.4).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java:29-87]()
- [ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx:84-88]()
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx:64-126]()

---

### Core Data Relationships

The following diagram maps the backend service operations to the underlying database tables to illustrate the persistence and structural flow.

**API to Database Mapping**
```mermaid
graph LR
    subgraph "Services"
        PS["ProjectService"]
        AS["AssetService"]
    end

    subgraph "MySQL Tables"
        T_P["afv_project"]
        T_S["afv_script"]
        T_SE["afv_script_episode"]
        T_A["afv_asset"]
        T_AI["afv_asset_item"]
    end

    PS -- "manages" --> T_P
    PS -- "manages" --> T_S
    PS -- "manages" --> T_SE
    AS -- "manages" --> T_A
    AS -- "manages" --> T_AI

    T_P -- "FK: project_id" --> T_S
    T_S -- "FK: script_id" --> T_SE
    T_P -- "FK: project_id" --> T_A
    T_A -- "FK: asset_id" --> T_AI
```
**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:53-64]()
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java:35-38]()
- [ai-fusion-video/src/main/resources/db/migration/V1__init_mysql.sql:130-310]()

---

# Page: Project Management

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx)
- ai-fusion-video-web/package.json
- ai-fusion-video/pom.xml
- ai-fusion-video/src/main/java/com/stonewu/fusion/FusionVideoApplication.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializer.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java
- ai-fusion-video/src/main/resources/db/migration/V1__init_mysql.sql
- ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md
- ai-fusion-video/src/test/java/com/stonewu/fusion/config/ApplicationTimeZoneInitializerTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/asset/AssetServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/project/ProjectServiceTests.java

</details>



The Project Management module serves as the foundational container for all creative workflows within the `ai-fusion-video` platform. It encapsulates global configurations, art style definitions, and multi-tenant access controls, acting as the parent entity for downstream Scripts, Storyboards, and Assets.

## Project Domain Model & Art Style Presets

The top-level object in the system hierarchy is the `Project` entity. It maintains structural metadata, ownership context, and visual style configurations that guide the AI generation pipeline.

### Key Entity: Project
The `Project` entity manages multi-tenancy and configuration attributes [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:33-34]():
- **Ownership**: Tracks `ownerType` (1 for Personal, 2 for Team) and `ownerId` to enforce strict isolation and collaborative access boundaries.
- **Art Style Configuration**: Stores `artStyle` (preset identifier or `"custom"`), `artStyleDescription`, `artStyleImagePrompt`, and `artStyleImageUrl` to ensure visual consistency across generated media [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx:88-107]().
- **Properties**: A JSON-mapped structure holding extensible metadata like project category types and display aspect ratios [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx:70-73]().

### Art Style Presets
The backend statically registers built-in artistic directions via `ArtStylePresets` [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:19-71](). These presets include:
- `cartoon_3d`: High-quality 3D cartoon animation style with global illumination and subsurface scattering [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:24-30]().
- `cg`: Next-generation CG animation with PBR rendering and ray tracing [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:32-38]().
- `realistic`: Hollywood cinematic photography with 35mm lens characteristics [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:40-46]().
- `anime_jp`: 2D Japanese anime style featuring cel shading and line work [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:48-54]().
- `anime_cn`: New Chinese style blending traditional ink wash with digital illustration [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:56-62]().
- `comic_us`: Modern American comic and action animation style with halftone patterns [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:64-70]().

**Diagram: Backend Entity & Service Flow**
```mermaid
graph TD
    PC["ProjectController"] --> PS["ProjectService"]
    PS --> PM["ProjectMapper"]
    PM --> DB[("afv_project")]
    PS --> ASP["ArtStylePresets"]
```
**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:46-75](), [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:19-71]()

---

## ProjectService & Access Control

`ProjectService` implements core business logic governing project lifecycles, access authorization, and workspace provisioning [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:46-148]().

### Access Control (`canAccessProject`)
Project authorization evaluates user permissions against multi-tenant boundaries [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:102-125]():
1. Checks if `ownerType` is personal and matches the target `userId` directly [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:110-112]().
2. Verifies explicit record presence in the project member mapping table [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:113-115]().
3. Validates team membership scoping through `TeamService` when projects belong to team entities [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:116-124]().

### Workspace Initialization
The service provides transactional workspace setup via `initializeWorkspace(Long projectId)`, which ensures that mandatory child containers (such as the default script and storyboard) exist before the user enters the creation studio [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:136-148]().

**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/service/project/ProjectService.java:46-148]()

---

## Project Settings & Frontend Implementation

The frontend interface for project configuration is implemented via Next.js App Router in `ProjectSettingsPage` [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx:64-204]().

### Configuration Parameters
- **Project Types**: Supported options include `"漫剧"`, `"短剧"`, `"动画"`, `"纪录片"`, `"宣传片"`, and `"MV"` [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx:52]().
- **Aspect Ratios**: Provides display formatting options like `"16:9"` (landscape), `"9:16"` (portrait), `"1:1"` (square), and `"4:3"` (traditional) [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx:55-60]().

### External Access & Storage Verification
The settings module verifies whether the system has public external access capabilities configured by auditing storage strategies and resource base URLs [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx:184-204](). It queries storage configurations via `storageConfigApi.list()` and inspects system parameters at `/api/system/config` to check if public storage or `resource_base_url` is active [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx:189-199]().

**Diagram: Frontend Settings & External Access Validation**
```mermaid
graph TD
    PSP["ProjectSettingsPage"] --> SCA["storageConfigApi"]
    PSP --> HTTP["http.get"]
    SCA --> SC["StorageController"]
    HTTP --> SYSC["SystemConfigController"]
```
**Sources:** [ai-fusion-video-web/app/(dashboard)/projects/[id]/settings/page.tsx:51-204]()

---

## REST API Reference

| Endpoint | Method | Description | Source |
| :--- | :--- | :--- | :--- |
| `/api/project/list` | GET | List all projects accessible to the current user | [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/project/ProjectController.java:48-51]() |
| `/api/project` | POST | Create a new project with title and optional properties | [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/project/ProjectController.java:53-58]() |
| `/api/project/{id}` | GET | Retrieve full project details including art style configurations | [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/project/ProjectController.java:41-45]() |
| `/api/project/{id}/members` | GET | List users possessing access privileges to the project | [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/project/ProjectController.java:76-79]() |
| `/api/project/presets/art-styles` | GET | Fetch global art style presets with reference paths and prompts | [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/project/ProjectController.java:99-109]() |

**Sources:** [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/project/ProjectController.java:30-110]()

---

# Page: Script Management

# Script Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/_components/episode-tree.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/_components/episode-tree.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/storage/page.tsx/settings/storage/page.tsx)
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/storyboard/vo/StoryboardEpisodeBindReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/storyboard/vo/StoryboardEpisodeCreateReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/storyboard/vo/StoryboardEpisodeUpdateReqVO.java
- ai-fusion-video/src/main/resources/prompts/agents/episode-scene-writer.system.md
- ai-fusion-video/src/main/resources/prompts/agents/episode-script-creator.system.md
- ai-fusion-video/src/main/resources/prompts/agents/episode-storyboard-writer.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-full-parse.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-full-parse_episode-scene-writer.override.md
- ai-fusion-video/src/main/resources/prompts/agents/script-story-to-script.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-story-to-script_episode-script-creator.override.md
- ai-fusion-video/src/main/resources/prompts/agents/script-to-storyboard.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-to-storyboard_episode-storyboard-writer.override.md

</details>



The Script system is the foundational content creation layer of 融光 (AI Fusion Video). It transforms raw creative concepts and text narratives into structured data entities (`Script`, `ScriptEpisode`, and `ScriptSceneItem`) that subsequent production domains—such as Storyboard Management and Asset Management—rely upon for frame generation, character consistency, and video composition.

---

## 1. Data Model and Entities

The script domain uses a three-level hierarchical database schema (`afv_script`, `afv_script_episode`, `afv_script_scene_item`). 

### 1.1 Key Entities
| Entity Class | Description | Key Fields |
| :--- | :--- | :--- |
| `Script` | Root narrative container for a project. | `projectId`, `title`, `parsingStatus`, `rawContent`, `storySynopsis` |
| `ScriptEpisode` | Individual chapter or episode record within a script. | `scriptId`, `title`, `episodeNumber`, `synopsis`, `sortOrder` |
| `ScriptSceneItem` | Granular scene containing dialogue, location, and actions. | `episodeId`, `sceneNumber`, `content`, `location`, `sortOrder`, `type` |

### 1.2 Entity Relationship Diagram (Natural Language Space to Code Entity Space)
This diagram maps abstract narrative concepts (Natural Language Space) to their corresponding backend persistence entities and service classes (Code Entity Space).

```mermaid
erDiagram
    "ProjectConcept" ||--|| "Script" : "persists_as"
    "Script" ||--o{ "ScriptEpisode" : "contains_chapters"
    "ScriptEpisode" ||--o{ "ScriptSceneItem" : "contains_scenes"

    "Script" {
        Long id
        Long projectId
        String title
        Integer parsingStatus
        String rawContent
    }
    "ScriptEpisode" {
        Long id
        Long scriptId
        String title
        Integer episodeNumber
        String synopsis
    }
    "ScriptSceneItem" {
        Long id
        Long episodeId
        Integer sceneNumber
        String content
        String location
    }
```
**Sources:** [ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/page.tsx:9-18]()

---

## 2. Backend Implementation

### 2.1 ScriptService
`ScriptService` encapsulates business logic for script persistence, team multi-tenancy enforcement via `TeamService.OwnerScope`, and caching layers.
*   **Singleton Project Constraint**: Enforces a strict one-to-one relationship where a project is restricted to a single root `Script` entity.
*   **Concurrency Control**: Updates to scene elements utilize optimistic locking via MyBatis-Plus versioning.
*   **Tenant Scoping**: All script queries and mutations inherit team-level boundaries via ownership checks.

### 2.2 ScriptController
Exposes REST endpoints consumed by the frontend client layer (`scriptApi`):
*   `GET /api/script/list`: Fetches script metadata by project identifier.
*   `GET /api/script/episode/{episodeId}/scenes`: Retrieves all sorted scene items for a given episode.

**Sources:** [ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/page.tsx:9-18]()

---

## 3. AI-Assisted Script Parsing Agents & Workflows

The platform leverages multi-agent orchestration via AgentScope v2 to parse raw text (`script_full_parse`) or expand story outlines (`script_story_to_script`) into structured database records.

### 3.1 Prompt Architecture
System prompt templates govern parsing behavior and structural constraints under `src/main/resources/prompts/agents/`:
*   `script-full-parse.system.md`: Instructs the primary parsing agent to segment text into episodes, cross-reference project assets, and invoke sub-agents (`episode-scene-writer`) [ai-fusion-video/src/main/resources/prompts/agents/script-full-parse.system.md:1-75]().
*   `episode-scene-writer.system.md`: Specialized sub-agent prompt enforcing strict JSON formatting and scene extraction rules (`scriptEpisodeId`, `scriptSceneItemId`) [ai-fusion-video/src/main/resources/prompts/agents/episode-scene-writer.system.md:1-74]().

### 3.2 AI Parsing Data Flow (Natural Language Space to Code Entity Space)
The following diagram connects user-facing UI actions and natural language inputs to backend agent orchestration classes and database entities.

```mermaid
sequenceDiagram
    participant UI as "ScriptTabPage / ParseScriptDialog"
    participant Ctrl as "ScriptController"
    participant Svc as "ScriptService"
    participant Agent as "AgentScopeRuntime"
    participant DB as "MySQL (afv_script_*)"

    UI->>Ctrl: "POST /api/script (rawContent)"
    Ctrl->>Svc: "createOrUpdateScript(rawContent)"
    Svc->>DB: "Insert Script (parsingStatus=PENDING)"
    UI->>Agent: "Execute script_full_parse Agent"
    Note over Agent: "Analyze raw text via LLM & map to ScriptEpisodes"
    Agent->>DB: "Batch insert ScriptEpisode records"
    Agent->>Agent: "Dispatch episode_scene_writer sub-agent"
    Agent->>DB: "Batch insert ScriptSceneItem records"
    Agent->>Ctrl: "Update parsingStatus = COMPLETED"
    UI->>Ctrl: "GET /api/script/list"
    Ctrl->>UI: "Return structured episodes and scenes"
```
**Sources:** [ai-fusion-video/src/main/resources/prompts/agents/script-full-parse.system.md:1-75](), [ai-fusion-video/src/main/resources/prompts/agents/episode-scene-writer.system.md:1-74](), [ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/page.tsx:137-164]()

---

## 4. Frontend Script Editor & Component Architecture

Located at `/projects/[id]/scripts`, the script workspace provides a multi-pane layout for reviewing and modifying narrative structures.

### 4.1 UI Component Structure
*   `ScriptTabPage`: Container managing active episode state, scene caches, and synchronization hooks [ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/page.tsx:31-169]().
*   `EpisodeTree`: Sidebar tree view supporting drag-and-drop scene reordering (`@dnd-kit`), episode expansion toggles, and item counting [ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/_components/episode-tree.tsx:112-170]().

### 4.2 Scene Management & Optimization Patterns
*   **Lazy Loading**: Scene data for individual episodes is fetched on-demand when expanded or focused, minimizing initial payload sizes [ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/page.tsx:107-123]().
*   **Dnd-Kit Integration**: Utilizes pointer and keyboard sensors to facilitate inline reordering of scene items within episodes [ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/_components/episode-tree.tsx:155-169]().

**Sources:** [ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/page.tsx:31-169](), [ai-fusion-video-web/app/(dashboard)/projects/[id]/scripts/_components/episode-tree.tsx:112-170]()

---

# Page: Storyboard Management

# Storyboard Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/edit-assets-dialog.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/edit-assets-dialog.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-card-view.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-card-view.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-ref-panel.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-ref-panel.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-table-view.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-table-view.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/video-gen-dialog.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/video-gen-dialog.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/page.tsx)
- ai-fusion-video-web/app/(dashboard)/projects/page.tsx/projects/page.tsx)
- ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx
- ai-fusion-video-web/components/dashboard/episode-parse-dialog.tsx
- ai-fusion-video-web/components/dashboard/image-input.tsx
- ai-fusion-video-web/components/dashboard/parse-script-dialog.tsx
- ai-fusion-video-web/components/dashboard/video-preview-dialog.tsx
- ai-fusion-video-web/components/ui/checkbox.tsx
- ai-fusion-video-web/lib/api/storyboard.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AsyncConfig.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/storyboard/StoryboardController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/storyboard/vo/StoryboardItemCreateReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/storyboard/vo/StoryboardItemUpdateReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/convert/storyboard/StoryboardConvert.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/storyboard/StoryboardEpisode.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/storyboard/StoryboardService.java
- ai-fusion-video/src/main/resources/db/migration/V1.0.5.0.2__add_episode_compose_video.sql

</details>



The Storyboard system serves as the visual blueprint of a project, bridging the gap between textual scripts and final video generation. It organizes content into a hierarchical structure of **Episodes**, **Scenes**, and **Shot Items**, providing both a high-level overview and granular control over every frame's parameters, ref panels, batch image/video generation dialogs, and episode video composition.

## 1. Storyboard Entity Hierarchy & Data Model

The storyboard domain is composed of four primary entities managed by `StoryboardService` [ai-fusion/src/main/java/com/stonewu/fusion/service/storyboard/StoryboardService.java:35-37]() and converted via `StoryboardConvert`:

| Entity | Description | Key Relationships |
|:---|:---|:---|
| `Storyboard` | The root container for a project's visual planning [ai-fusion-video-web/lib/api/storyboard.ts:6-20](). | Belongs to a `Project`. |
| `StoryboardEpisode` | Represents a single episode or major chapter [ai-fusion-video-web/lib/api/storyboard.ts:32-48](). | Belongs to a `Storyboard`. |
| `StoryboardScene` | Corresponds to a specific location/time setting [ai-fusion-video-web/lib/api/storyboard.ts:50-64](). | Belongs to an `Episode`. |
| `StoryboardItem` | A single "Shot" (镜头) with visual and technical metadata [ai-fusion-video-web/lib/api/storyboard.ts:66-107](). | Belongs to a `Scene` and `Storyboard`. |

### Storyboard Item Metadata
A `StoryboardItem` contains comprehensive fields for AI generation and production tracking:
*   **Visuals & Frames**: `imageUrl`, `generatedImageUrl`, `referenceImageUrl`, `firstFrameImageUrl`, `lastFrameImageUrl`, `firstFramePrompt`, `lastFramePrompt`, `videoUrl`, `generatedVideoUrl`, `videoPrompt` [ai-fusion-video-web/lib/api/storyboard.ts:75-84]().
*   **Camera Work**: `shotType` (景别), `duration`, `cameraMovement` (运镜), `cameraAngle`, `cameraEquipment`, `focalLength`, `transition` [ai-fusion-video-web/lib/api/storyboard.ts:85-97]().
*   **Content & Audio**: `content`, `sceneExpectation`, `dialogue`, `sound`, `soundEffect`, `music`, `remark` [ai-fusion-video-web/lib/api/storyboard.ts:87-101]().
*   **Asset References**: `characterIds`, `sceneAssetItemId`, `propIds` [ai-fusion-video-web/lib/api/storyboard.ts:98-100]().

Sources: [ai-fusion-video-web/lib/api/storyboard.ts:6-107](), [ai-fusion/src/main/java/com/stonewu/fusion/service/storyboard/StoryboardService.java:35-37]()

---

## 2. Technical Architecture: Service, Controller & Convert

The backend implementation follows a strict 3-tier architecture with REST endpoints mapped in `StoryboardController` backed by `StoryboardService` and data transformation via `StoryboardConvert`.

### Storyboard Management Flow
```mermaid
graph TD
    subgraph "Frontend Space"
        UI["StoryboardTabPage"]
        API["storyboardApi (axios)"]
    end

    subgraph "Code Entity Space"
        SC["StoryboardController"]
        SS["StoryboardService"]
        SConv["StoryboardConvert"]
        M["MyBatis-Plus Mappers"]
        DB[("afv_storyboard_* tables")]
    end

    UI -- "Calls" --> API
    API -- "REST (JSON)" --> SC
    SC -- "Transforms via" --> SConv
    SC -- "Invokes" --> SS
    SS -- "SQL" --> M
    M -- "Persistence" --> DB
```
Sources: [ai-fusion/src/main/java/com/stonewu/fusion/controller/storyboard/StoryboardController.java:37-41](), [ai-fusion/src/main/java/com/stonewu/fusion/service/storyboard/StoryboardService.java:35-37](), [ai-fusion/src/main/java/com/stonewu/fusion/convert/storyboard/StoryboardConvert.java]()

---

## 3. Frame References & Batch Generation Dialogs

Every `StoryboardItem` can specify precise **first frames (首帧)** and **last frames (尾帧)** to guide video generation models (such as SVD or Kling/Runway adapters).

### Frame Reference Management
- **`StoryboardFrameReferenceDialog`**: Provides UI to configure prompts and generate or manually upload reference images for first and last frames [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx:166-188]().
- **Default Prompts**: Built automatically using project art style description, shot type, camera angle, content, and instructions (`buildDefaultFramePrompt` / `buildDefaultBatchFramePrompt`) [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx:31-69]().

### Batch Dialogs
- **`BatchGenDialog`**: Handles batch generation of assets or frames across multiple scenes/items [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-ref-panel.tsx:132-223]().
- **`VideoGenDialog`**: Manages batch video generation tasks dispatched through the task queue.

Sources: [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx:31-188](), [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-ref-panel.tsx:132-223]()

---

## 4. Frontend Views & Reference Panel

The Storyboard interface supports high-density layout modes and contextual inspection.

### View Modes & Ref Panel
| Component | Purpose / Implementation |
|:---|:---|
| `StoryboardTableView` | Spreadsheet-like grid with resizable columns, custom width storage in `localStorage`, row drag-and-drop reordering, and `EditableCell` integration [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-table-view.tsx:123-143](). |
| `StoryboardCardView` | Visual-first grid layout using `@dnd-kit` for card drag-and-drop sorting, media mode toggles, and direct video preview triggers [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-card-view.tsx:38-108](). |
| `StoryboardRefPanel` | Sidebar inspector displaying characters, props, and scene assets bound to current storyboard items [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-ref-panel.tsx:46-62](). |

### Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User Storyboard View"]
        TMode["Table / Card Modes"]
    end

    subgraph "Code Entity Space"
        Page["StoryboardTabPage"]
        TableView["StoryboardTableView"]
        CardView["StoryboardCardView"]
        RefPanel["StoryboardRefPanel"]
        Service["StoryboardService"]
        
        subgraph "API & Domain Models"
            Item["StoryboardItem"]
            Scene["StoryboardScene"]
            Episode["StoryboardEpisode"]
        end
    end

    User -- "Interacts" --> TMode
    TMode -- "Renders" --> TableView
    TMode -- "Renders" --> CardView
    Page -- "Loads" --> Episode
    Page -- "Fetches Scenes" --> Scene
    RefPanel -- "Inspects Assets" --> Item
    Item -- "Persisted via" --> Service
```
Sources: [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/page.tsx:36-48](), [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-table-view.tsx:123-153](), [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-card-view.tsx:38-88](), [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-ref-panel.tsx:46-62]()

---

## 5. Episode Video Composition

Once individual shot videos are generated for an episode, the system can compose them into a continuous master video file.

- **Backend Controller**: `StoryboardController` exposes `/api/storyboard/episode/{id}/compose-video` which invokes `VideoComposeService.submitCompose(id, userId)` [ai-fusion/src/main/java/com/stonewu/fusion/controller/storyboard/StoryboardController.java:142-147]().
- **State Tracking**: `StoryboardEpisode` tracks `composeStatus` (`0` unstarted, `1` composing, `2` completed, `3` failed), `composedVideoUrl`, and `composeErrorMsg` [ai-fusion-video-web/lib/api/storyboard.ts:29-48]().
- **Migration Support**: Database schema updates supporting episode composition are provisioned via Flyway under `V1.0.5.0.2__add_episode_compose_video.sql` [ai-fusion-video/src/main/resources/db/migration/V1.0.5.0.2__add_episode_compose_video.sql]().

Sources: [ai-fusion/src/main/java/com/stonewu/fusion/controller/storyboard/StoryboardController.java:142-147](), [ai-fusion-video-web/lib/api/storyboard.ts:29-48](), [ai-fusion-video/src/main/resources/db/migration/V1.0.5.0.2__add_episode_compose_video.sql]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx)
- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-frame-reference-dialog.tsx)
- ai-fusion-video-web/app/(dashboard)/projects/page.tsx/projects/page.tsx)
- ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx
- ai-fusion-video-web/components/dashboard/generation-workbench.tsx
- ai-fusion-video-web/components/dashboard/generation/generation-history.tsx
- ai-fusion-video-web/components/dashboard/image-input.tsx
- ai-fusion-video-web/components/dashboard/parse-script-dialog.tsx
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/generation/ImageTask.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/generation/VideoTask.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/image/consumer/ImageGenerationConsumer.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/video/consumer/VideoGenerationConsumer.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/generation/video/consumer/VideoGenerationConsumerTests.java

</details>



Asset management in 融光 (AI Fusion Video) provides a structured architecture to store, categorize, and utilize visual consistency entities—specifically characters, props, and scenes. These domain objects serve as the foundational context for AI-assisted script parsing, storyboard layout, and image/video generation pipelines, ensuring visual continuity across episodes and shots.

---

## 1. Domain Entities

The asset system relies on two primary persistence entities: `Asset` (the main conceptual container) and `AssetItem` (specific visual variations and reference images).

### 1.1 Asset
The `Asset` entity represents a high-level conceptual item within a project (e.g., protagonist, key prop, primary location).

| Field | Description | Code Reference |
|:---|:---|:---|
| `type` | Category identifier: `character`, `scene`, or `prop` | [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/asset/Asset.java]() |
| `name` | Display name of the asset | [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/asset/Asset.java]() |
| `description` | Summary description or lore | [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/asset/Asset.java]() |
| `properties` | JSON string containing type-specific attributes (e.g., appearance, personality, relationship) | [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/asset/Asset.java]() |
| `ownerType` | Ownership scope: `1` (Personal) or `2` (Team) | [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java]() |

### 1.2 AssetItem
An `AssetItem` represents a distinct visual reference variant tied to a parent `Asset`.

| Field | Description | Code Reference |
|:---|:---|:---|
| `assetId` | Foreign key referencing parent `Asset` | [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/asset/AssetItem.java]() |
| `itemType` | Visual subtype: `initial`, `three_view`, or `variant` | [ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx:84-88]() |
| `imageUrl` | Resolved URL pointing to the high-resolution reference image | [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/asset/AssetItem.java]() |
| `properties` | JSON properties including detailed appearance text | [ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx:157-160]() |

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/asset/Asset.java](), [ai-fusion-video/src/main/java/com/stonewu/fusion/entity/asset/AssetItem.java](), [ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx]()

---

## 2. Backend Implementation

### 2.1 AssetService Logic
The `AssetService` encapsulates the business rules, validation logic, and data aggregation for assets.

*   **Access Control**: The permission check validates whether a user possesses proper project membership or team ownership scopes before executing read or write operations [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java]().
*   **Hierarchical Aggregation**: `listWithItemsByProject` executes grouped queries to fetch main assets alongside their corresponding `AssetItem` lists in a single round-trip [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java]() [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx:67-67]().

### Data Flow: Asset Creation
Title: Asset Creation Data Flow
```mermaid
sequenceDiagram
    participant U as "User (Frontend Space)"
    participant AC as "AssetController"
    participant AS as "AssetService"
    participant AM as "AssetMapper (MyBatis)"
    participant DB as "afv_asset (MySQL)"

    U->>AC: POST /api/asset (Create Request)
    AC->>AS: create(Asset)
    AS->>AS: validate(coverUrl / payload)
    AS->>AS: resolveOwnerScope(userId)
    AS->>AM: insert(asset)
    AM->>DB: INSERT INTO afv_asset
    DB-->>AS: Generated Primary Key ID
    AS-->>AC: Persisted Asset Entity
    AC-->>U: CommonResult<Asset>
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/asset/AssetService.java]()

---

## 3. Frontend Components & Asset Management UI

### 3.1 Project Assets Page & Sidebar
The main asset workspace at `app/(dashboard)/projects/[id]/assets/page.tsx` provides split-pane navigation:
*   `AssetSidebar`: Lists assets filtered by category (`character`, `scene`, `prop`) and search keywords [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx:54-55]().
*   `MasterAssetForm` and `AssetItemTabs`: Manage the attributes of the selected master asset and its visual item variations [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx:11-13]().

### 3.2 Asset Detail Sheet & Cover Selector
The `AssetDetailSheet` manages property editing and cover selection:
*   **Dynamic Properties**: Automatically identifies long-text keys (such as `description`, `relationship`, `appearance`, `personality`) and renders multi-row `Textarea` elements [ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx:66-66]().
*   **Cover Selector**: Opens `CoverSelectorDialog` allowing users to select an image from existing items across project assets to act as the primary visual representation [ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx:139-151]().

### 3.3 Image Input and Storage Integration
The `ImageInput` component unifies URL input and local file uploading:
*   **Mode Toggle**: Switches between direct URL input and local file drop zones [ai-fusion-video-web/components/dashboard/image-input.tsx:41-41]().
*   **Storage Upload**: Delegates file binary uploads to `uploadFile`, which routes through the `MediaStorageService` facade (Local storage or S3) [ai-fusion-video-web/components/dashboard/image-input.tsx:51-51]().

Sources: [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx](), [ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx](), [ai-fusion-video-web/components/dashboard/image-input.tsx]()

---

## 4. Generation Workbench & Asset Generation Integration

The `GenerationWorkbench` component (`components/dashboard/generation-workbench.tsx`) works alongside image and video generation queues to produce and refine visual assets.

*   **Model Selection & Capabilities**: Loads enabled AI models (`aiModelApi.listByType`) and resolves generation capabilities (supported aspect ratios, resolutions, limits) via `resolveGenerationCapabilities` [ai-fusion-video-web/components/dashboard/generation-workbench.tsx:81-110]().
*   **Pipeline Enqueuing**: Dispatches background tasks via `ImageGenerationConsumer` or `VideoGenerationConsumer`, creating `ImageTask` / `VideoTask` database records backed by Redis queues [ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/image/consumer/ImageGenerationConsumer.java:69-80]().
*   **Asset Association**: Generated result items can be directly promoted to project assets or attached as reference frames using `GenerationHistory` and `GenerationAssetDialog` [ai-fusion-video-web/components/dashboard/generation/generation-history.tsx:68-68]().

### Natural Language to Code Entity Space: Asset Generation & Management
Title: Asset Generation and Management Architecture Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (UI & Workflows)"
        UI_PAGE["Project Assets Page"]
        UI_SHEET["Asset Detail Sheet & Cover Selector"]
        UI_WORKBENCH["Generation Workbench"]
    end

    subgraph "Code Entity Space (Java/TypeScript Implementation)"
        API_ASSET["assetApi (TypeScript Client)"]
        CTRL_ASSET["AssetController (Java)"]
        SVC_ASSET["AssetService (Java)"]
        REPO_ASSET["AssetMapper / afv_asset (MySQL)"]
        
        API_GEN["generationApi (TypeScript Client)"]
        CONSUMER_IMG["ImageGenerationConsumer (Java)"]
        TASK_IMG["ImageTask / ImageItem Entities"]
        QUEUE_REDIS["RedisTaskQueue (Redis)"]
    end

    UI_PAGE --> API_ASSET
    UI_SHEET --> API_ASSET
    UI_WORKBENCH --> API_GEN

    API_ASSET --> CTRL_ASSET
    CTRL_ASSET --> SVC_ASSET
    SVC_ASSET --> REPO_ASSET

    API_GEN --> CONSUMER_IMG
    CONSUMER_IMG --> QUEUE_REDIS
    CONSUMER_IMG --> TASK_IMG

    style REPO_ASSET stroke-dasharray: 5 5
    style TASK_IMG stroke-dasharray: 5 5
```
Sources: [ai-fusion-video-web/app/(dashboard)/projects/[id]/assets/page.tsx](), [ai-fusion-video-web/components/dashboard/asset-detail-sheet.tsx](), [ai-fusion-video-web/components/dashboard/generation-workbench.tsx](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/image/consumer/ImageGenerationConsumer.java]()

---

## 5. Art Style Presets

While distinct from individual project assets, `ArtStylePresets` define global stylistic parameters applied during asset generation.

*   **Preset Definitions**: Static configurations for visual styles such as 3D cartoon, CG render, realistic, and anime [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java]() [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx:111-111]().
*   **Prompt Injection**: Each preset contains an `imagePrompt` appended to generation requests to ensure stylistic consistency across characters, props, and scenes [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java]().

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java](), [ai-fusion-video-web/app/(dashboard)/projects/[id]/page.tsx]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(dashboard)/error.tsx/error.tsx)
- ai-fusion-video-web/app/(dashboard)/layout.tsx/layout.tsx)
- ai-fusion-video-web/app/error.tsx
- ai-fusion-video-web/app/global-error.tsx
- ai-fusion-video-web/app/globals.css
- ai-fusion-video-web/app/layout.tsx
- ai-fusion-video-web/components/application-error-boundary.tsx
- ai-fusion-video-web/components/client-error-boundary.tsx
- ai-fusion-video-web/components/dashboard/app-header.tsx
- ai-fusion-video-web/components/dashboard/assistant/assistant-brand-icon.tsx
- ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx
- ai-fusion-video-web/components/dashboard/assistant/composer.tsx
- ai-fusion-video-web/components/dashboard/assistant/conversation-navigation.tsx
- ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx
- ai-fusion-video-web/components/dashboard/assistant/launcher.tsx
- ai-fusion-video-web/components/dashboard/assistant/title-bar.tsx
- ai-fusion-video-web/components/dashboard/notification-panel/history.test.ts
- ai-fusion-video-web/components/dashboard/shared/ai-task-display.ts
- ai-fusion-video-web/components/ui/animated-theme-toggler.tsx

</details>



The frontend of **融光 (AI Fusion Video)** is a modern, high-performance web application built with **Next.js 16** (App Router) and **React 19** [ai-fusion-video-web/package.json:36-39](). It serves as the primary interface for managing the AI video creation lifecycle, script editing, storyboard generation, real-time multi-agent interactions via Server-Sent Events (SSE), and dockable assistant widgets.

The application leverages a decoupled architecture, communicating with the Spring Boot backend via a centralized Axios client layer and managing complex UI states (like streaming reasoning and assistant modes) through **Zustand**.

### Core Technology Stack

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Framework** | Next.js 16 (App Router) | Routing, SSR/SSG, and layout management [ai-fusion-video-web/package.json:36]() |
| **UI Library** | React 19 / Tailwind CSS v4 | Component-driven UI and utility-first styling [ai-fusion-video-web/package.json:38,56]() |
| **State Management** | Zustand | Lightweight, hook-based global state stores [ai-fusion-video-web/package.json:45]() |
| **Components** | Radix UI / Lucide / Ant Design X | Accessible primitives and markdown/AI UI themes [ai-fusion-video-web/package.json:22,34]() |
| **Communication** | Axios / SSE | RESTful API requests and real-time event streaming [ai-fusion-video-web/package.json:30]() |

Sources: [ai-fusion-video-web/package.json:1-60](), [ai-fusion-video-web/app/globals.css:1-120]()

---

### Application Architecture & Component Mapping

The frontend follows the Next.js App Router convention under `ai-fusion-video-web/app/`, wrapping global providers in `RootLayout` [ai-fusion-video-web/app/layout.tsx:33-67]() and handling authenticated routing in `DashboardLayout` [ai-fusion-video-web/app/(dashboard)/layout.tsx:23-143]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Dash["Dashboard & Navigation"]
        NL_Assist["融光 Assistant Widget"]
        NL_Pipe["AI Pipeline UI"]
    end

    subgraph "Code Entity Space"
        CE_Layout["DashboardLayout<br/>ai-fusion-video-web/app/(dashboard)/layout.tsx"] --> CE_Header["AppHeader<br/>ai-fusion-video-web/components/dashboard/app-header.tsx"]
        CE_Layout --> CE_Sidebar["SidebarNav<br/>ai-fusion-video-web/components/dashboard/sidebar-nav.tsx"]
        
        CE_Assist["AssistantDockSlot<br/>ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx"] --> CE_Launcher["AssistantLauncher<br/>ai-fusion-video-web/components/dashboard/assistant/launcher.tsx"]
        CE_Assist --> CE_Window["AssistantWindow<br/>ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx"]
        CE_Window --> CE_Composer["AssistantComposer<br/>ai-fusion-video-web/components/dashboard/assistant/composer.tsx"]
        
        CE_Pipe["Pipeline Store & SSE<br/>ai-fusion-video-web/lib/store/pipeline-store.ts"]
    end

    NL_Dash --> CE_Layout
    NL_Assist --> CE_Assist
    NL_Pipe --> CE_Pipe
```
Sources: [ai-fusion-video-web/app/(dashboard)/layout.tsx:23-143](), [ai-fusion-video-web/components/dashboard/app-header.tsx:84-116](), [ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx:83-120](), [ai-fusion-video-web/components/dashboard/assistant/launcher.tsx:27-33](), [ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx:60-74]()

---

### High-Level Sub-Topics

#### 4.1 Dashboard & Navigation
The primary shell for authenticated users, combining `DashboardLayout`, `SidebarNav`, and `AppHeader`. It manages responsive layout states, global sidebar collapse persistence, and project context loading [ai-fusion-video-web/app/(dashboard)/layout.tsx:23-143]().
*   For details, see [Dashboard & Navigation](#4.1).

Sources: [ai-fusion-video-web/app/(dashboard)/layout.tsx:23-143](), [ai-fusion-video-web/components/dashboard/app-header.tsx:84-216]()

#### 4.2 AI Pipeline UI
Handles interaction with background multi-agent pipelines via SSE connection reduction, event timeline streaming, notification panels, and tool-call cards managed through `pipeline-store` [ai-fusion-video-web/components/dashboard/app-header.tsx:102-111]().
*   For details, see [AI Pipeline UI](#4.2).

Sources: [ai-fusion-video-web/components/dashboard/app-header.tsx:102-111]()

#### 4.3 融光 Assistant Widget
A dockable, multi-mode AI assistant interface supporting collapsed, docked right-side, floating movable window, and maximized states. It includes `AssistantLauncher`, `AssistantDockSlot`, `AssistantWindow`, conversation navigation, and an advanced composer with `@/` references and attachments [ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx:83-120](), [ai-fusion-video-web/components/dashboard/assistant/launcher.tsx:27-33](), [ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx:60-74]().
*   For details, see [融光 Assistant Widget](#4.3).

Sources: [ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx:83-120](), [ai-fusion-video-web/components/dashboard/assistant/launcher.tsx:27-33](), [ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx:60-74](), [ai-fusion-video-web/components/dashboard/assistant/composer.tsx:59-123]()

#### 4.4 Settings Pages
Provides user-facing configuration panels for AI model providers, API keys, system settings, storage strategies, user profiles, and agent skills/MCP settings [ai-fusion-video-web/components/dashboard/app-header.tsx:28-69]().
*   For details, see [Settings Pages](#4.4).

Sources: [ai-fusion-video-web/components/dashboard/app-header.tsx:28-69]()

#### 4.5 API Client Layer
Encapsulates Axios-based communication modules, automatic auth token refresh interception, API definitions for projects, scripts, storyboards, assets, and proxy routing [ai-fusion-video-web/app/layout.tsx:46]().
*   For details, see [API Client Layer](#4.5).

Sources: [ai-fusion-video-web/app/layout.tsx:46]()

#### 4.6 Error Handling & Resilience (Frontend)
Provides robust React error boundaries (`ApplicationErrorBoundary`, `ClientErrorBoundary`), region fallbacks (`ErrorRegionFallback`), and toast-based API error classifiers (`toast-api-error`) [ai-fusion-video-web/app/(dashboard)/layout.tsx:16-19](), [ai-fusion-video-web/app/layout.tsx:9-10]().
*   For details, see [Error Handling & Resilience (Frontend)](#4.6).

Sources: [ai-fusion-video-web/app/(dashboard)/layout.tsx:16-19](), [ai-fusion-video-web/app/layout.tsx:9-10]()

#### 4.7 Shared UI Component Library
Contains reusable UI primitive components under `components/ui/` (such as button, select, checkbox, confirm-dialog, overlay scroll area) and theme provider setup using Tailwind CSS and OKLCH color variables [ai-fusion-video-web/app/globals.css:52-120](), [ai-fusion-video-web/app/layout.tsx:33-64]().
*   For details, see [Shared UI Component Library](#4.7).

Sources: [ai-fusion-video-web/app/globals.css:52-120](), [ai-fusion-video-web/app/layout.tsx:33-64]()

---

### Data Flow & State Management

The frontend bridges user interactions to backend services through Zustand state stores and Axios/SSE data channels.

```mermaid
graph LR
    subgraph "User Interface Layer"
        UI_Comp["React Components<br/>(ai-fusion-video-web/components/)"]
        ZustandStore["Zustand Stores<br/>(ai-fusion-video-web/lib/store/)"]
    end

    subgraph "Network Layer"
        AxiosClient["Axios API Client<br/>(ai-fusion-video-web/lib/api/)"]
        SSEStream["SSE Event Stream"]
    end

    subgraph "Backend Services"
        SpringBoot["Spring Boot Controllers"]
        AgentScope["AgentScope Runtime"]
    end

    UI_Comp -- "User Action" --> ZustandStore
    ZustandStore -- "Dispatch REST" --> AxiosClient
    AxiosClient -- "HTTP Request" --> SpringBoot
    AgentScope -- "Streaming Events" --> SSEStream
    SSEStream -- "Update State" --> ZustandStore
    ZustandStore -- "Re-render" --> UI_Comp
```
Sources: [ai-fusion-video-web/app/(dashboard)/layout.tsx:30-42](), [ai-fusion-video-web/components/dashboard/app-header.tsx:87-94]()

---

# Page: Dashboard & Navigation

# Dashboard & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(auth)/register/page.tsx/register/page.tsx)
- ai-fusion-video-web/app/(dashboard)/error.tsx/error.tsx)
- ai-fusion-video-web/app/(dashboard)/layout.tsx/layout.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx/settings/users/page.tsx)
- ai-fusion-video-web/app/error.tsx
- ai-fusion-video-web/app/global-error.tsx
- ai-fusion-video-web/components/application-error-boundary.tsx
- ai-fusion-video-web/components/client-error-boundary.tsx
- ai-fusion-video-web/components/dashboard/app-header.tsx
- ai-fusion-video-web/components/dashboard/notification-panel/history.test.ts
- ai-fusion-video-web/components/dashboard/sidebar-nav.tsx
- ai-fusion-video-web/components/ui/animated-theme-toggler.tsx
- ai-fusion-video-web/lib/api/auth.ts
- ai-fusion-video-web/lib/api/system-init.ts
- ai-fusion-video-web/lib/api/types.ts
- ai-fusion-video-web/lib/api/user.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemConfigController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java

</details>



The Dashboard and Navigation structure forms the foundational user interface for the **融光 (AI Fusion Video)** application. It provides a multi-level navigation system that transitions from global system management to project-specific workflows, utilizing a responsive layout with real-time state synchronization.

## Dashboard Layout (`DashboardLayout`)

The application uses a persistent shell defined in the `DashboardLayout` component (`ai-fusion-video-web/app/(dashboard)/layout.tsx`). This layout manages the high-level orchestration of the header, sidebar, and content area.

### Implementation Details
- **State Hydration**: The layout monitors authentication status using `useAuthStore` and ensures the UI only renders after the store has successfully hydrated [ai-fusion-video-web/app/(dashboard)/layout.tsx:31-42]().
- **Project Context Integration**: When a user navigates to a specific project (URL matching `/projects/:id`), the layout automatically extracts the project ID and fetches project metadata via `projectApi.get` to provide context to the sidebar [ai-fusion-video-web/app/(dashboard)/layout.tsx:50-78]().
- **Responsive Design**: It implements a floating mobile drawer and a desktop collapsible floating card sidebar [ai-fusion-video-web/app/(dashboard)/layout.tsx:126-173]().
- **Runtime Auth Check**: Detects user logout state changes and triggers a router replacement to `/login` [ai-fusion-video-web/app/(dashboard)/layout.tsx:87-91]().

### Component Hierarchy & Data Flow
The following diagram illustrates how the `DashboardLayout` bridges the application state to the UI entities.

**UI Shell & State Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["UserSession"]
        ProjectCtx["CurrentProjectContext"]
        NavState["NavigationState"]
    end

    subgraph "Code Entity Space"
        Layout["DashboardLayout"]
        AuthStore["useAuthStore"]
        ProjApi["projectApi.get"]
        SideNav["SidebarNav"]
        Header["AppHeader"]
        Notifier["VersionUpdateNotifier"]
    end

    AuthStore -- "isAuthenticated" --> Layout
    ProjApi -- "setProjectState" --> Layout
    Layout -- "prop: project" --> SideNav
    Layout -- "render" --> Header
    Layout -- "render" --> Notifier
    User -.-> AuthStore
    ProjectCtx -.-> ProjApi
    NavState -.-> SideNav
```
Sources: [ai-fusion-video-web/app/(dashboard)/layout.tsx:30-143]()

---

## Sidebar Navigation (`SidebarNav`)

The `SidebarNav` component (`ai-fusion-video-web/components/dashboard/sidebar-nav.tsx`) dynamically generates navigation items based on the current URL path and user permissions.

### Navigation Modes & Logic
The sidebar switches between several distinct navigation modes depending on the matched `pathname`:
1.  **Project Detail Mode**: Active when `projectId` is parsed from `/projects/[id]`. Displays project-specific sub-routes: "概览", "剧本", "分镜", "资产", and "设置" [ai-fusion-video-web/components/dashboard/sidebar-nav.tsx:47-54]().
2.  **Dashboard Mode**: Displays global overview and analytics [ai-fusion-video-web/components/dashboard/sidebar-nav.tsx:38-41]().
3.  **Project List & Asset Modes**: Displays list views for projects and assets [ai-fusion-video-web/components/dashboard/sidebar-nav.tsx:43-58]().
4.  **Settings Mode**: Dynamically filters settings items based on user roles (`admin` role checks) to include general settings, user lists, profile, AI configurations, agent configs, and storage settings [ai-fusion-video-web/components/dashboard/sidebar-nav.tsx:86-108]().

### Navigation Mapping Reference
| Key | Label | Icon | Route Pattern |
| :--- | :--- | :--- | :--- |
| `overview` | 概览 | `LayoutDashboard` | `/projects/[id]` |
| `scripts` | 剧本 | `BookOpen` | `/projects/[id]/scripts` |
| `storyboards` | 分镜 | `Film` | `/projects/[id]/storyboards` |
| `assets` | 资产 | `Images` | `/projects/[id]/assets` |
| `ai-models` | AI 配置 | `Bot` | `/settings/ai-models` |

Sources: [ai-fusion-video-web/components/dashboard/sidebar-nav.tsx:38-108]()

---

## App Header & Theme Toggler (`AppHeader`)

The `AppHeader` component (`ai-fusion-video-web/components/dashboard/app-header.tsx`) provides top-level navigation, branding, pipeline task center integration, and user profile controls.

### Implementation Details
- **Responsive Navigation**: Integrates with `MenuBar` and supports three-tier adaptation (full text+icon, icon-only, hamburger menu) [ai-fusion-video-web/components/dashboard/app-header.tsx:82-96]().
- **Pipeline Task Restoration**: Automatically restores running background pipelines on mount via `restoreRunningPipelines()` and listens to visibility changes to resume SSE connections [ai-fusion-video-web/components/dashboard/app-header.tsx:119-131]().
- **Animated Theme Toggler**: The `AnimatedThemeToggler` component (`ai-fusion-video-web/components/ui/animated-theme-toggler.tsx`) handles light/dark mode transitions utilizing the browser `document.startViewTransition` API with radial clipping animations anchored on the toggler button coordinates [ai-fusion-video-web/components/ui/animated-theme-toggler.tsx:36-127]().

**Navigation & Theme Toggling Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["UserClickToggleTheme"]
        NavClick["PrimaryNavigationClick"]
    end

    subgraph "Code Entity Space"
        Toggler["AnimatedThemeToggler"]
        ViewTrans["document.startViewTransition"]
        Header["AppHeader"]
        Router["NextRouter.push"]
    end

    UserAction --> Toggler
    Toggler -- "CheckAPI" --> ViewTrans
    ViewTrans -- "ClipPathAnimation" --> Toggler
    NavClick --> Header
    Header --> Router
```
Sources: [ai-fusion-video-web/components/dashboard/app-header.tsx:148-154](), [ai-fusion-video-web/components/ui/animated-theme-toggler.tsx:36-113]()

---

## Error Boundaries & Resilience

The dashboard layout integrates robust client error handling to ensure localized crashes do not blank out the entire application shell.

### Error Boundary Stack
- **Global Error (`GlobalError`)**: Handles top-level uncaught runtime errors at the HTML document level (`ai-fusion-video-web/app/global-error.tsx`) [ai-fusion-video-web/app/global-error.tsx:11-38]().
- **Root Error (`RootError`)**: Catches route segment errors (`ai-fusion-video-web/app/error.tsx`) [ai-fusion-video-web/app/error.tsx:10-31]().
- **Dashboard Segment Error (`DashboardError`)**: Provides localized error recovery panels for dashboard sub-routes (`ai-fusion-video-web/app/(dashboard)/error.tsx`) [ai-fusion-video-web/app/(dashboard)/error.tsx:10-31]().
- **Client Error Boundary (`ClientErrorBoundary`)**: React component implementing `componentDidCatch` to catch rendering errors and trigger toast notifications (`ai-fusion-video-web/components/client-error-boundary.tsx`) [ai-fusion-video-web/components/client-error-boundary.tsx:17-46]().

Sources: [ai-fusion-video-web/app/error.tsx:1-31](), [ai-fusion-video-web/app/global-error.tsx:1-38](), [ai-fusion-video-web/app/(dashboard)/error.tsx:1-31](), [ai-fusion-video-web/components/client-error-boundary.tsx:1-46]()

---

# Page: AI Pipeline UI

# AI Pipeline UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/capability-preset-select.tsx/settings/ai-models/_components/capability-preset-select.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/fetch-remote-models-dialog.tsx/settings/ai-models/_components/fetch-remote-models-dialog.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/model-config-form.tsx/settings/ai-models/_components/model-config-form.tsx)
- ai-fusion-video-web/components/dashboard/agent-pipeline/index.tsx
- ai-fusion-video-web/components/dashboard/agent-pipeline/state.test.ts
- ai-fusion-video-web/components/dashboard/agent-pipeline/state.ts
- ai-fusion-video-web/components/dashboard/agent-pipeline/timeline.tsx
- ai-fusion-video-web/components/dashboard/agent-pipeline/types.ts
- ai-fusion-video-web/components/dashboard/agent-pipeline/use-agent-pipeline.ts
- ai-fusion-video-web/components/dashboard/generation/generation-model-picker.tsx
- ai-fusion-video-web/components/dashboard/notification-panel/detail.tsx
- ai-fusion-video-web/components/dashboard/notification-panel/history.ts
- ai-fusion-video-web/components/dashboard/notification-panel/timeline.tsx
- ai-fusion-video-web/components/dashboard/shared/tool-call-argument-metadata.ts
- ai-fusion-video-web/components/dashboard/shared/tool-call-arguments.tsx
- ai-fusion-video-web/components/dashboard/stream-markdown.tsx
- ai-fusion-video-web/components/dashboard/stream-think.tsx
- ai-fusion-video-web/lib/api/ai-assistant.ts
- ai-fusion-video-web/lib/store/assistant-connection-coordinator.ts
- ai-fusion-video-web/lib/store/assistant-runtime.ts
- ai-fusion-video-web/lib/store/pipeline-store.ts
- ai-fusion-video-web/lib/store/pipeline-timeline.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java
- ai-fusion-video/src/main/resources/db/migration/V1.0.4.0.1__expand_script_and_agent_message_text_columns.sql
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentProjectionRecoveryIT.java

</details>



## Purpose and Scope
This page documents the frontend implementation of the multi-agent execution pipeline in the Next.js application (`ai-fusion-video-web`). It provides a real-time, streaming interface for monitoring AI reasoning, tool invocations, nested sub-agent activities, and durable execution states. The system relies on **Zustand** for global task and pipeline store management (`[ai-fusion-video-web/lib/store/pipeline-store.ts:1-1098]()`), **Server-Sent Events (SSE)** for reactive updates, and specialized UI components like `StreamThink` and `StreamMarkdown` for structured markdown and thought streams (`[ai-fusion-video-web/components/dashboard/stream-think.tsx:1-103]()`, `[ai-fusion-video-web/components/dashboard/stream-markdown.tsx:1-157]()`).

---

## Architecture Overview & Data Flow

The AI Pipeline UI follows a decoupled reactive architecture where the frontend maintains a local state projection synchronized with backend event journals and Redis-backed SSE message streams.

```mermaid
graph TD
    subgraph "Backend Entity Space"
        ReActAgent["ReActAgent"] --> StreamingEventHook["StreamingEventHook"]
        StreamingEventHook --> AiStreamRedisService["AiStreamRedisService"]
        AgentMessageProjectionService["AgentMessageProjectionService"] --> AgentEventJournal["AgentEventJournal"]
    end

    subgraph "Frontend Entity Space"
        pipelineStream["pipelineStream API"] --> pipelineStore["pipelineStore (Zustand)"]
        pipelineStore --> pipelineEventHandler["createPipelineEventHandler"]
        pipelineEventHandler --> NotificationPanel["NotificationPanel & PipelineDetailPanel"]
    end

    AiStreamRedisService -. "SSE EventStream" .-> pipelineStream
```
**Sources:** `[ai-fusion-video-web/lib/store/pipeline-store.ts:1-116]`, `[ai-fusion-video-web/lib/api/ai-assistant.ts:83-121]`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java:36-74]`

---

## State Management: `pipeline-store` & `pipeline-timeline`

The `pipeline-store` module serves as the central hub for active AI jobs and notification dispatching (`[ai-fusion-video-web/lib/store/pipeline-store.ts:86-154]()`). It manages a collection of `PipelineTask` entries, tracking lifecycle statuses (`running`, `done`, `error`, `cancelled`), timelines, sequence numbers, and data invalidation counters.

### Key State Entities & Interfaces
| Entity / Interface | Code Path / Definition | Role |
| :--- | :--- | :--- |
| `PipelineTask` | `[ai-fusion-video-web/lib/store/pipeline-store.ts:70-82]()` | High-level wrapper representing an AI job or task item in the task center. |
| `PipelineState` | `[ai-fusion-video-web/lib/store/pipeline-store.ts:47-68]()` | Encapsulates active run metadata, reasoning buffers, and timeline arrays. |
| `TimelineItem` | `[ai-fusion-video-web/lib/store/pipeline-store.ts:21-22]()` | Discrete timeline entries (`content`, `reasoning`, `tool`). |
| `InvalidationType` | `[ai-fusion-video-web/lib/store/pipeline-store.ts:43-43]()` | Data invalidation domain keys (`assets`, `scripts`, `storyboards`) used to trigger page refetches upon tool completion. |

**Sources:** `[ai-fusion-video-web/lib/store/pipeline-store.ts:1-116]()`

---

## SSE Event Handling, Reduction & Reconnection

The frontend consumes streaming updates via `EventSource` wrappers inside `ai-pipeline.ts` and `ai-assistant.ts`. The event lifecycle is managed by `pipelineEventLifecycle`, handling token refreshing for SSE streams (`[ai-fusion-video-web/lib/api/ai-assistant.ts:172-252]()`), sequence tracking, and automatic reconnection.

```mermaid
graph TD
    subgraph "Natural Language & Event Space"
        NL_Event["AiChatStreamEvent OutputType"] --> EventReducer["reducePipelineEvent"]
    end

    subgraph "Code Entity Space"
        EventReducer --> ReasoningBlock["state.ts: appendReasoningToTimeline"]
        EventReducer --> ToolCallBlock["pipeline-timeline.ts: createPersistedSettledTool"]
        EventReducer --> SubAgentBlock["timeline.tsx: SubAgentCard"]
    end
```
**Sources:** `[ai-fusion-video-web/lib/api/ai-assistant.ts:83-121]()`, `[ai-fusion-video-web/components/dashboard/agent-pipeline/state.ts:76-131]()`, `[ai-fusion-video-web/lib/store/pipeline-timeline.ts:1-50]()`

### Reconnection and Sync Semantics
When network disruptions or page visibility changes occur, `resumePipelineConnections` restores the active SSE consumer using durable run cursors (`[ai-fusion-video-web/lib/store/pipeline-store.ts:151-154]()`). If a session is selected, `loadPipelineContent` fetches historical messages via `messagesToTimeline` to reconstruct timeline items without replaying raw journal records `[ai-fusion-video-web/components/dashboard/notification-panel/history.ts:213-244]()`.

**Sources:** `[ai-fusion-video-web/lib/store/pipeline-store.ts:146-154]`, `[ai-fusion-video-web/components/dashboard/notification-panel/history.ts:213-244]`

---

## UI Components: NotificationPanel, AgentPipeline & Timeline

### NotificationPanel & PipelineDetailPanel
The `NotificationPanel` (`[ai-fusion-video-web/components/dashboard/notification-panel/detail.tsx:115-219]()`) provides a global sliding drawer or expandable popover acting as the AI Task Center. It renders task states, elapsed timers (`ElapsedText`), and supports cancellation workflows (`cancelPipeline`) using `Button` components with loading indicators.

### MessageTimeline & Tool-Call Cards
The message timeline renders structured items using `@tanstack/react-virtual` for performance optimization with large execution logs (`[ai-fusion-video-web/components/dashboard/notification-panel/timeline.tsx:12-49]()`).
- **`ToolCallCard`**: Renders tool invocation details, argument previews, and structured results or errors (`[ai-fusion-video-web/components/dashboard/notification-panel/timeline.tsx:203-214]()`).
- **Sub-Agent Integration**: Nested actions inside sub-agent tool calls are routed to child timeline arrays (`SubTimelineItem`) rendered via `SubAgentCard` (`[ai-fusion-video-web/components/dashboard/notification-panel/timeline.tsx:231-237]()`).

**Sources:** `[ai-fusion-video-web/components/dashboard/notification-panel/detail.tsx:115-219]`, `[ai-fusion-video-web/components/dashboard/notification-panel/timeline.tsx:12-237]`

---

## Reasoning & Markdown Rendering: `StreamThink` & `StreamMarkdown`

The UI separates inner monologue (reasoning) from primary content streaming via specialized wrapper components:
- **`StreamThink`**: Integrates with Ant Design X's `Think` component (`[ai-fusion-video-web/components/dashboard/stream-think.tsx:86-102]()`). It manages elapsed duration calculation (`useReasoningElapsedMs`), auto-scrolling during streaming, and collapsible state views.
- **`StreamMarkdown`**: Wraps `@ant-design/x-markdown` (`[ai-fusion-video-web/components/dashboard/stream-markdown.tsx:135-156]()`) with syntax highlighting (`react-syntax-highlighter`) supporting light/dark theme synchronization and custom table/code blocks.

**Sources:** `[ai-fusion-video-web/components/dashboard/stream-think.tsx:1-103]`, `[ai-fusion-video-web/components/dashboard/stream-markdown.tsx:1-157]`

---

## Durable Projection & History Integration

On the backend, `AgentMessageProjectionService` projects committed agent events from `AgentEventJournal` into persistent `AgentMessage` records (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java:51-89]()`). When the frontend loads historical conversations, `messagesToTimeline` parses these messages back into `TimelineItem` structures, preserving deterministic ordering and projection keys verified in integration tests (`[ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentProjectionRecoveryIT.java:95-146]()`).

**Sources:** `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java:36-89]`, `[ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentProjectionRecoveryIT.java:95-146]`

---

## UI State to Backend Event Mapping

| UI Component / Store State | Frontend Code Entity | Backend Event / Service Entity |
| :--- | :--- | :--- |
| Reasoning Block | `TimelineItem (type: reasoning)` / `StreamThink` | `REASONING` / `THINKING_BLOCK_DELTA` via `StreamingEventHook` |
| Tool Ingestion | `TimelineItem (type: tool, status: calling)` | `TOOL_CALL` / `ToolCallInfo` |
| Sub-Agent Scope | `TimelineItem.children` (`SubTimelineItem[]`) | Event with `parentToolCallId` and `agentName` |
| Task Settlement | `PipelineTask.status = "done" \| "error"` | `DONE` / `ERROR` output type or `RunTerminalCoordinator` |
| Data Invalidation | `PipelineStoreState.invalidation` | `AgentMessageProjectionService` & tool execution success |

**Sources:** `[ai-fusion-video-web/lib/store/pipeline-store.ts:47-98]`, `[ai-fusion-video-web/components/dashboard/agent-pipeline/state.ts:76-131]`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java:36-161]`

---

# Page: 融光 Assistant Widget

# 融光 Assistant Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/globals.css
- ai-fusion-video-web/components/dashboard/agent-pipeline/state.ts
- ai-fusion-video-web/components/dashboard/agent-pipeline/types.ts
- ai-fusion-video-web/components/dashboard/assistant/assistant-brand-icon.tsx
- ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx
- ai-fusion-video-web/components/dashboard/assistant/composer.tsx
- ai-fusion-video-web/components/dashboard/assistant/conversation-navigation.tsx
- ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx
- ai-fusion-video-web/components/dashboard/assistant/geometry.ts
- ai-fusion-video-web/components/dashboard/assistant/launcher.tsx
- ai-fusion-video-web/components/dashboard/assistant/message-list.tsx
- ai-fusion-video-web/components/dashboard/assistant/title-bar.tsx
- ai-fusion-video-web/components/dashboard/assistant/use-assistant-message-scroll.ts
- ai-fusion-video-web/components/dashboard/assistant/user-message-bubble.tsx
- ai-fusion-video-web/components/dashboard/notification-panel/history.ts
- ai-fusion-video-web/components/dashboard/notification-panel/timeline.tsx
- ai-fusion-video-web/components/dashboard/overlay-scroll-area.tsx
- ai-fusion-video-web/components/dashboard/shared/ai-task-display.ts
- ai-fusion-video-web/lib/api/ai-assistant.ts
- ai-fusion-video-web/lib/store/assistant-connection-coordinator.ts
- ai-fusion-video-web/lib/store/assistant-runtime.ts
- ai-fusion-video-web/lib/store/assistant-store.ts
- ai-fusion-video-web/lib/store/assistant-types.ts
- ai-fusion-video-web/lib/store/pipeline-timeline.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentExecutionFactory.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentProjectionRecoveryIT.java

</details>



The **融光 Assistant Widget** is the dockable, multi-modal AI assistant interface embedded within the Next.js frontend (`ai-fusion-video-web`). It provides real-time interaction with AgentScope v2 conversational pipelines, supporting multiple dock layout modes, gesture-driven launcher dragging, advanced scroll physics, `@/` context references, multimodal attachments, and robust SSE stream state reconciliation.

---

## 1. Dock-Slot Modes & Window Geometry

The assistant manages four primary layout modes via `AssistantDockSlot` and `AssistantWindow`:
- **Collapsed**: Displayed as a draggable floating launcher button (`AssistantLauncher`).
- **Docked**: Pinned to the right edge of the application workspace, shrinking the main layout container dynamically.
- **Floating**: A free-floating movable window with custom width, height, and coordinates (`normalRect`).
- **Maximized**: Expanded to fill the viewport (with padding), automatically utilized on mobile viewports.

Window geometry operations and coordinate clamping are handled under `ai-fusion-video-web/components/dashboard/assistant/geometry.ts` and managed by `useAssistantDockLayout` and `useAssistantStore`.

```mermaid
graph TD
    subgraph "Layout States"
        A["Collapsed"] -->|Open Action| B["Floating"]
        A -->|Open Action| C["Docked"]
        A -->|Open Action| D["Maximized"]
        B -->|Toggle Dock| C
        C -->|Toggle Maximize| D
        D -->|Restore| B
    end
```

Sources: ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx, ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx

---

## 2. Launcher & Drag Physics

The `AssistantLauncher` component ai-fusion-video-web/components/dashboard/assistant/launcher.tsx renders a floating trigger button equipped with pointer-capture drag physics. 
- **Pointer Events**: Listens to pointer down, move, and up events to update launcher screen coordinates while clamping against viewport boundaries using `clampLauncherPosition`.
- **Status Waves**: Dynamically exhibits animated status rings (`idle`, `running`, `completed`) when active execution background events occur.

```mermaid
sequenceDiagram
    participant User
    participant Launcher as AssistantLauncher
    participant Store as useAssistantStore

    User->>Launcher: onPointerDown (Capture ID)
    User->>Launcher: onPointerMove (Calculate Delta)
    Launcher->>Store: clampLauncherPosition & schedulePaint
    User->>Launcher: onPointerUp / Release
    Launcher->>Store: updateLauncherPosition (Persist)
```

Sources: ai-fusion-video-web/components/dashboard/assistant/launcher.tsx

---

## 3. Assistant Store & Connection Coordinator

State is centralized in `useAssistantStore` ai-fusion-video-web/lib/store/assistant-store.ts alongside an underlying connection coordinator that manages Server-Sent Events (SSE) lifecycles.

```mermaid
graph TD
    subgraph "State & Transport Architecture"
        S["useAssistantStore"] -->|Manages Runtimes| R["AssistantConversationRuntime"]
        R -->|Active Stream| C["Connection Coordinator"]
        C -->|Fetch SSE /api/ai-assistant/...| B["Spring Boot Backend"]
        B -->|Events Stream| C
        C -->|Dispatch Actions| S
    end
```

Sources: ai-fusion-video-web/lib/store/assistant-store.ts, ai-fusion-video-web/lib/api/ai-assistant.ts

---

## 4. Message List, Segmentation & Scroll Physics

`AssistantMessageList` ai-fusion-video-web/components/dashboard/assistant/message-list.tsx segments raw conversation messages and active pipeline timelines into renderable conversation segments. 
- **Scroll Physics**: `useAssistantMessageScroll` ai-fusion-video-web/components/dashboard/assistant/use-assistant-message-scroll.ts tracks viewport pinning, auto-following during streaming token emissions (`animateToBottom`), user scroll detachment, and "Back to Bottom" jump triggers.

```mermaid
graph TD
    subgraph "Scroll Physics Engine"
        M["New Stream Token / Message"] -->|Check Detach State| D{Is Detached?}
        D -->|No| A["animateToBottom / pinToBottom"]
        D -->|Yes| B["Show Back-To-Bottom Indicator"]
        U["User Scroll Wheel / Touch"] -->|Distance > Threshold| Detach["Set isDetached = true"]
    end
```

Sources: ai-fusion-video-web/components/dashboard/assistant/message-list.tsx, ai-fusion-video-web/components/dashboard/assistant/use-assistant-message-scroll.ts

---

## 5. Composer, References & Multimodal Inputs

The composer element (`AssistantComposer`) supports rich inputs, including:
- **`@/` References**: Contextual entity selectors (projects, scripts, storyboards, assets) passed via `autoReferences` or `referencesJson` ai-fusion-video-web/lib/api/ai-assistant.ts).
- **Multimodal Attachments**: Images, videos, audios, and files sent via `multimodalInputs` using base64 or URL transports.

Sources: ai-fusion-video-web/lib/api/ai-assistant.ts

---

## 6. Backend Projection Bridge

On the backend, `AgentMessageProjectionService` ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java reconstructs and persists conversation messages deterministically from committed event journals, feeding clean historical message sequences back to the widget.

Sources: ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java

---

# Page: Settings Pages

# Settings Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(auth)/forgot-password/page.tsx/forgot-password/page.tsx)
- ai-fusion-video-web/app/(auth)/login/page.tsx/login/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/agents/_components/mcp-servers-section.tsx/settings/agents/_components/mcp-servers-section.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills-section.tsx/settings/agents/_components/skills-section.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/ai-model-dialog.tsx/settings/ai-models/_components/ai-model-dialog.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/model-config-support.tsx/settings/ai-models/_components/model-config-support.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/page.tsx/settings/ai-models/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/general/page.tsx/settings/general/page.tsx)
- ai-fusion-video-web/components/dashboard/model-vendor-icon.tsx
- ai-fusion-video-web/lib/api/comfyui-workflow.ts
- ai-fusion-video-web/proxy.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/vo/PasswordResetRequestVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/vo/PasswordResetSubmitVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/MailService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java
- ai-fusion-video/src/main/resources/model-presets/deepseek/text.json
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/ModelPresetServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowServiceTests.java

</details>



## Purpose and Scope

The Settings module serves as the primary administrative and configuration control plane for 融光 (AI Fusion Video). It spans both the Spring Boot backend (`ai-fusion-video`) and the Next.js frontend (`ai-fusion-video-web`), providing unified management interfaces for external AI provider APIs, ComfyUI workflows, system-wide parameters, storage strategies, agent capabilities (Skills and Model Context Protocol servers), user profiles, and multi-tenant user/team administration.

---

## 1. AI Models & ComfyUI Workflow Configuration

The AI models settings interface allows administrators to configure large language models, image generation engines, and video synthesis pipelines. The domain model separates connection credentials (`ApiConfig`) from specific model definitions (`AiModel`) and native workflow configurations (`ComfyUiWorkflow`).

### Architecture & Data Flow
1. **ApiConfig & AiModel Management**: Providers are defined via `ApiConfig`, holding base URLs, auth keys, and protocol selectors [ai-fusion-video-web/app/(dashboard)/settings/ai-models/page.tsx:81-114](). Specific models map to these configs and specify capability overrides.
2. **ComfyUI Workflow Integration**: For local or dedicated ComfyUI instances, the `ComfyUiWorkflowManagerDialog` manages imported API-JSON graphs, input/output node bindings, and immutable version publishing (`ComfyUiWorkflowService`) [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx:27-59](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:30-68]().

```mermaid
graph TD
    UI["AiModelsPage"] --> Dialog["ComfyUiWorkflowManagerDialog"]
    Dialog --> Client["comfyuiWorkflowApi"]
    Client --> Ctrl["ComfyUiWorkflowController"]
    Ctrl --> Svc["ComfyUiWorkflowService"]
    Svc --> Mapper["ComfyUiWorkflowMapper"]
    Svc --> VerMapper["ComfyUiWorkflowVersionMapper"]
    Mapper --> DB[(MySQL afv_comfyui_workflow)]
    VerMapper --> DBVer[(MySQL afv_comfyui_workflow_version)]

    subgraph "Code Entity Space"
        Svc
        Ctrl
        Mapper
        VerMapper
    end
```
*Sources:* `[ai-fusion-video-web/app/(dashboard)/settings/ai-models/page.tsx:81-114]()`, `[ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx:27-59]`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:30-68]()`

---

## 2. General System & Storage Settings

General system settings govern application-wide runtime configurations stored in the `afv_system_config` table, such as public base URLs and public registration flags.

### Storage Backends
Storage configuration is mediated through the `StorageStrategy` interface, supporting `LOCAL` and `S3` (MinIO, Aliyun OSS) implementations. The backend ensures transaction safety when switching the default storage provider via `StorageConfigController`.

```mermaid
sequenceDiagram
    participant UI as GeneralSettingsPage
    participant API as SystemConfigController
    participant Svc as SystemConfigService
    participant DB as MySQL afv_system_config

    UI->>API: GET /api/system/config
    API->>Svc: getAllConfigs()
    Svc->>DB: selectList()
    DB-->>UI: List<SystemConfig>
    
    UI->>API: PUT /api/system/config
    API->>Svc: updateConfigBatch()
    Svc->>DB: updateOrInsert()
```
*Sources:* `[ai-fusion-video-web/app/(dashboard)/settings/general/page.tsx:80-116]()`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java:21-57]()`

---

## 3. Agents: Skills & MCP Configuration

The Agent settings page empowers users to configure personal operational guidelines (`Skills`) and external Model Context Protocol (`MCP`) servers.

### Skills and MCP Architecture
* **Skills Section (`SkillsSection`)**: Manages Markdown-formatted instruction prompts (`SKILL.md` schema) stored per user (`AgentUserSkill`), enabling direct invocation via `/` in the assistant chat [ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills-section.tsx:31-73]().
* **MCP Servers Section (`McpServersSection`)**: Connects to remote HTTP or SSE transport endpoints (`AgentMcpServer`), dynamically querying available tool definitions for agent execution [ai-fusion-video-web/app/(dashboard)/settings/agents/_components/mcp-servers-section.tsx:95-157]().

```mermaid
graph TD
    SubUI["SkillsSection"] --> Api["agentConfigApi"]
    McpUI["McpServersSection"] --> Api
    Api --> AgentCtrl["AgentConfigController"]
    AgentCtrl --> AgentSvc["AgentConfigService"]
    AgentSvc --> SkillRepo["AgentSkillRepository"]
    AgentSvc --> McpRegistry["AgentMcpServerRegistry"]

    subgraph "Agent Subsystem Code Space"
        AgentSvc
        SkillRepo
        McpRegistry
    end
```
*Sources:* `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills-section.tsx:31-73]()`, `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/mcp-servers-section.tsx:95-157]()`

---

## 4. User Profile, Authentication & Account Settings

User account management covers self-service profile updates, password modification, and token refreshing handled by `AuthController` and `UserService`.

### Key Auth Operations
* **Profile Update (`updateProfile`)**: Allows users to modify their nickname, email, and phone number [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:136-143]() -> [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:111-130]().
* **Password Change (`changePassword`)**: Requires validation against the stored BCrypt-encoded password hash before updating [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:145-152]() -> [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:132-147]().

*Sources:* `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:136-152]()`, `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:111-147]()`

---

## 5. User & Team Management UI

Administration of users and multi-tenant teams is restricted to users holding the `admin` role. 

### Implementation Highlights
* **Pagination & Filtering**: Fetches paginated user lists via `userService.getPage` filtered by username, nickname, or account status [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:82-89]().
* **Team Isolation**: Enforces multi-tenancy boundaries through `OwnerScope` and `TeamService`, attaching each registered user to a default personal team upon initialization.

*Sources:* `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:82-89]()`

---

# Page: API Client Layer

# API Client Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/docker-publish.yml
- ai-fusion-video-web/Dockerfile
- ai-fusion-video-web/app/(dashboard)/settings/_shared.ts/settings/_shared.ts)
- ai-fusion-video-web/components/dashboard/agent-pipeline/state.ts
- ai-fusion-video-web/components/dashboard/agent-pipeline/types.ts
- ai-fusion-video-web/components/dashboard/notification-panel/history.ts
- ai-fusion-video-web/components/dashboard/notification-panel/timeline.tsx
- ai-fusion-video-web/lib/api/ai-assistant.ts
- ai-fusion-video-web/lib/api/ai-model.ts
- ai-fusion-video-web/lib/api/client.ts
- ai-fusion-video-web/lib/api/team.ts
- ai-fusion-video-web/lib/store/assistant-connection-coordinator.ts
- ai-fusion-video-web/lib/store/assistant-runtime.ts
- ai-fusion-video-web/lib/store/pipeline-timeline.ts
- ai-fusion-video/Dockerfile
- ai-fusion-video/docker-build/.gitignore
- ai-fusion-video/docker-build/Dockerfile
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiModelController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiModelCreateReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiModelRespVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AiModelUpdateReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AiModel.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AiModelService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/ApiConfigService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/run/AgentMessageProjectionService.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/integration/AgentProjectionRecoveryIT.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/AiModelServiceTests.java

</details>



The **API Client Layer** serves as the central communication bridge between the Next.js frontend and the Spring Boot backend. It provides a type-safe, modularized interface for consuming RESTful endpoints, multi-agent Server-Sent Events (SSE) streaming, and error resilience workflows.

## Core HTTP Client & Auth Token Refresh

The frontend utilizes an `axios`-based HTTP client configured with request and response interceptors (`http`) to handle JWT authentication token injection, automated token refreshing, and unified response wrapping (`CommonResult`) [ai-fusion-video-web/lib/api/client.ts:22-240]().

### Request Lifecycle & Interceptors
1. **Request Interceptor**: Automatically inspects `localStorage` for `auth-storage`, extracts the active `accessToken`, and injects it as a `Bearer` token into the `Authorization` header, bypassing public authentication routes like login and registration [ai-fusion-video-web/lib/api/client.ts:14-19](), [ai-fusion-video-web/lib/api/client.ts:89-97]().
2. **Response Interceptor & Refresh Queue**: When a request fails with a `401 Unauthorized` status, the client intercepts the error, checks for a stored `refreshToken`, and queues concurrent failed requests while executing a single token refresh request against `/api/auth/refresh` [ai-fusion-video-web/lib/api/client.ts:100-115](), [ai-fusion-video-web/lib/api/client.ts:155-189](). If refreshing fails, it clears local credentials and routes the user back to the login page via `handleAuthFailure()` [ai-fusion-video-web/lib/api/client.ts:60-70](), [ai-fusion-video-web/lib/api/client.ts:225-236]().

**Diagram: Request Interceptor and Token Refresh Lifecycle**

```mermaid
graph TD
    subgraph "Frontend Client Space (ai-fusion-video-web/lib/api/)"
        Req["HTTP Request http.get/post()"] --> Intercept["Request Interceptor getAuthStorage()"]
        Intercept --> Send["Dispatch to API_BASE_URL"]
        Send --> Resp["Response Interceptor"]
    end

    subgraph "Backend Security Space (com.stonewu.fusion)"
        Send --> Filter["TokenAuthenticationFilter"]
        Filter --> Controller["Spring RestController"]
    end

    Resp -- "Status 401" --> CheckRefresh{"Has refreshToken & not retry?"}
    CheckRefresh -->|Yes| Queue["isRefreshing = true, Push to failedQueue"]
    Queue --> RefreshCall["axios.post(/api/auth/refresh)"]
    RefreshCall -->|Success| ProcessQ["processQueue() with new accessToken"]
    ProcessQ --> Retry["Retry Original Request with Bearer Token"]
    CheckRefresh -->|No| Fail["handleAuthFailure() -> Redirect /login"]
```
**Sources:** [ai-fusion-video-web/lib/api/client.ts:22-240]()

---

## SSE Streaming & Authenticated Fetch

Because standard browser `EventSource` instances do not support custom authorization headers or POST bodies cleanly, the system implements a dedicated `authenticatedFetch` mechanism within the assistant and pipeline modules [ai-fusion-video-web/lib/api/ai-assistant.ts:172-252]().

* **Token Synchronization**: Retrieves tokens from storage and manages a parallel token refresh queue specifically tailored for long-lived SSE streams (`refreshTokenForSSE`) [ai-fusion-video-web/lib/api/ai-assistant.ts:136-239]().
* **Stream Callbacks**: Handles streaming chunks (`AiChatStreamEvent`) containing reasoning updates (`REASONING`), content increments (`CONTENT`), tool execution notifications (`TOOL_CALL`), and completion markers (`DONE`) [ai-fusion-video-web/lib/api/ai-assistant.ts:83-121]().

**Sources:** [ai-fusion-video-web/lib/api/ai-assistant.ts:83-252]()

---

## API Modules Reference

The client layer is organized into domain-specific modules matching the backend controller structures:

| Module File | Domain Scope | Key Functions / Entities |
| :--- | :--- | :--- |
| `lib/api/auth.ts` | Authentication & Registration | `login`, `register`, `refreshToken` [ai-fusion-video-web/lib/api/auth.ts:9-39]() |
| `lib/api/ai-model.ts` | AI Provider & Model Management | `AiModel`, `ApiConfig`, `ModelPreset`, `aiModelApi.listByType` [ai-fusion-video-web/lib/api/ai-model.ts:6-24]() |
| `lib/api/ai-assistant.ts` | AI Assistant & ReAct Loop | `AiChatReq`, `AiChatStreamEvent`, `ToolConfirmationDecision` [ai-fusion-video-web/lib/api/ai-assistant.ts:31-121]() |
| `lib/api/ai-pipeline.ts` | Durable Agent Pipeline & SSE | Pipeline execution states, event reducers, and run cursors [ai-fusion-video-web/lib/api/ai-assistant.ts:83-121]() |
| `lib/api/project.ts` | Project Management & Settings | Project list, art style presets, aspect ratios, and configurations |
| `lib/api/script.ts` | Script & Episode/Scene Management | Script parsing agents, episode trees, scene breakdown APIs |
| `lib/api/storyboard.ts` | Storyboard Hierarchy & Generation | Storyboard items, frame references, batch image/video dialog APIs |
| `lib/api/asset.ts` | Asset & AssetItem Management | Character, prop, scene assets, generation workbench APIs |
| `lib/api/storage.ts` | Media Storage & Resolution | Storage strategy configuration, media URL resolution facade |
| `lib/api/team.ts` | Team & Multi-Tenancy Management | Tenant OwnerScope, role controllers, user membership APIs |
| `lib/api/system.ts` | System Configuration & Init | `getInitStatus`, `setupAdmin`, system version checking |
| `lib/api/comfyui-workflow.ts` | ComfyUI Workflows & Bindings | Workflow wizard steps, API/UI JSON validation, node bindings |

**Sources:** [ai-fusion-video-web/lib/api/ai-assistant.ts:31-121](), [ai-fusion-video-web/lib/api/ai-model.ts:6-24]()

---

## Shared TypeScript Types

The frontend maintains strict interface mappings to align with backend DTO responses:

| Frontend Type | Backend Equivalent | Description |
| :--- | :--- | :--- |
| `CommonResult<T>` | `CommonResult<T>` | Unified wrapper containing `code`, `msg`, and `data` [ai-fusion-video-web/lib/api/types.ts:4-8]() |
| `PageResult<T>` | `PageResult<T>` | Standardized pagination response format [ai-fusion-video-web/lib/api/types.ts:61-64]() |
| `UserRespVO` | `UserRespVO` | User profile, authentication, and role claims [ai-fusion-video-web/lib/api/types.ts:35-45]() |
| `AiModel` | `AiModelRespVO` | AI model metadata, provider ID, and capability parameters [ai-fusion-video-web/lib/api/ai-model.ts:6-24]() |
| `AiChatStreamEvent` | `AiChatStreamRespVO` | Incremental event updates from the agent execution pipeline [ai-fusion-video-web/lib/api/ai-assistant.ts:83-121]() |

**Sources:** [ai-fusion-video-web/lib/api/types.ts:1-64](), [ai-fusion-video-web/lib/api/ai-model.ts:6-102](), [ai-fusion-video-web/lib/api/ai-assistant.ts:83-121]()

---

## Code Entity Mapping

This diagram bridges frontend API client functions to their corresponding Spring Boot controllers and security filters.

```mermaid
graph TD
    subgraph "Frontend API Client Space"
        A["aiModelApi.listByType()"]
        B["authApi.login()"]
        C["aiAssistantApi stream fetch"]
    end

    subgraph "Backend Controller Space"
        D["AiModelController.listByType()"]
        E["AuthController.login()"]
        F["AiAssistantController.chatStream()"]
    end

    subgraph "Security & Filters"
        G["TokenAuthenticationFilter"]
        H["SecurityConfig.securityFilterChain()"]
    end

    A -- "GET /api/ai/model/list" --> G
    B -- "POST /api/auth/login" --> E
    C -- "GET /api/ai/assistant/stream" --> G
    G --> H
    G --> D
    G --> F
```

**Sources:** [ai-fusion-video-web/lib/api/ai-model.ts:217-246](), [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AiModelController.java:45-127](), [ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java:33-83]()

---

## Error Handling & Resilience

The API client implements structured error processing:
1. **Payload Unwrapping**: Response interceptors automatically inspect `CommonResult.code`. Non-zero error codes throw normalized application errors extracted from response payloads [ai-fusion-video-web/lib/api/client.ts:118-127]().
2. **AuthFlowError Classification**: Session expirations and failed token refreshes raise `AuthFlowError` instances carrying specific error codes (`AUTH_SESSION_EXPIRED_ERROR_CODE`, `AUTH_REFRESH_FAILED_ERROR_CODE`) to trigger application-level error boundaries and recovery modals [ai-fusion-video-web/lib/api/client.ts:145-153](), [ai-fusion-video-web/lib/api/client.ts:228-235]().

**Sources:** [ai-fusion-video-web/lib/api/client.ts:118-240]()

---

# Page: Error Handling & Resilience (Frontend)

# Error Handling & Resilience (Frontend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(dashboard)/error.tsx/error.tsx)
- ai-fusion-video-web/app/(dashboard)/layout.tsx/layout.tsx)
- ai-fusion-video-web/app/error.tsx
- ai-fusion-video-web/app/global-error.tsx
- ai-fusion-video-web/components/application-error-boundary.tsx
- ai-fusion-video-web/components/client-error-boundary.tsx
- ai-fusion-video-web/components/dashboard/app-header.tsx
- ai-fusion-video-web/components/dashboard/notification-panel/history.test.ts
- ai-fusion-video-web/components/error-recovery-panel.tsx
- ai-fusion-video-web/components/error-region-fallback.tsx
- ai-fusion-video-web/components/global-client-error-notifier.tsx
- ai-fusion-video-web/components/ui/animated-theme-toggler.tsx
- ai-fusion-video-web/lib/api/toast-api-error.ts
- ai-fusion-video-web/lib/auth-flow-error.ts
- ai-fusion-video-web/lib/client-error-policy.test.ts
- ai-fusion-video-web/lib/client-error-policy.ts
- ai-fusion-video-web/lib/client-error.ts

</details>



## Purpose and Scope

This page documents the frontend error handling, resilience, and recovery infrastructure in the Next.js 16 / React 19 application (`ai-fusion-video-web`). It covers the multi-tier error boundary architecture, client-error classification and policy rules, global error notification (`GlobalClientErrorNotifier`), API error toasts (`toast-api-error`), authentication-flow error routing (`auth-flow-error`), and interactive recovery components (`ErrorRecoveryPanel` and `ErrorRegionFallback`).

Sources:
- `ai-fusion-video-web/app/error.tsx:1-31`
- `ai-fusion-video-web/app/global-error.tsx:1-38`
- `ai-fusion-video-web/components/client-error-boundary.tsx:1-46`

---

## 1. Multi-Tier Error Boundary Architecture

The application implements a hierarchical error boundary system to isolate runtime failures, prevent white-screen crashes, and maximize user productivity by keeping stable navigation layouts intact.

```mermaid
graph TD
    sub5["GlobalError Root"] -->|catches unhandled root exceptions| sub4["GlobalError (global-error.tsx)"]
    sub4 --> sub3["ApplicationErrorBoundary (application-error-boundary.tsx)"]
    sub3 --> sub2["DashboardLayout / Route Layouts (app/(dashboard)/layout.tsx)"]
    sub2 --> sub1["ClientErrorBoundary (client-error-boundary.tsx)"]
    sub1 --> sub0["Component / Feature UI"]

    style sub5 fill:none,stroke:#333,stroke-width:2px
    style sub4 fill:none,stroke:#333,stroke-width:2px
    style sub3 fill:none,stroke:#333,stroke-width:2px
    style sub2 fill:none,stroke:#333,stroke-width:2px
    style sub1 fill:none,stroke:#333,stroke-width:2px
    style sub0 fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Natural Language to Code Entity Mapping of Error Boundary Layers*

### Root and Global Errors
- **`GlobalError` (`ai-fusion-video-web/app/global-error.tsx`)**: Acts as the ultimate safety net for catastrophic layout/rendering errors during root hydration. It renders an independent HTML shell (`html`, `body`), initializes a `Toaster` instance, and displays an `ErrorRecoveryPanel` [ai-fusion-video-web/app/global-error.tsx:11-38]().
- **`RootError` (`ai-fusion-video-web/app/error.tsx`)**: Captures top-level route segment errors, invoking `notifyClientError` and presenting recovery options (`reset` and redirect to `/dashboard`) [ai-fusion-video-web/app/error.tsx:10-31]().

### Dashboard and Route-Level Boundaries
- **`DashboardError` (`ai-fusion-video-web/app/(dashboard)/error.tsx`)**: Scoped to the dashboard layout. It preserves the persistent navigation and sidebars while rendering an `ErrorRecoveryPanel` inside the main view port [ai-fusion-video-web/app/(dashboard)/error.tsx:10-31]().
- **`ApplicationErrorBoundary` (`ai-fusion-video-web/components/application-error-boundary.tsx`)**: Wraps primary client page trees using `ClientErrorBoundary` keyed by `pathname`, allowing users to retry specific workspace views without full page reloads [ai-fusion-video-web/components/application-error-boundary.tsx:8-34]().
- **`ClientErrorBoundary` (`ai-fusion-video-web/components/client-error-boundary.tsx`)**: A React Class Component implementing `getDerivedStateFromError` and `componentDidCatch`. It logs errors via `notifyClientError` and renders custom fallback UI or functions (`fallback(error, reset)`) [ai-fusion-video-web/components/client-error-boundary.tsx:17-46]().

Sources:
- `ai-fusion-video-web/app/error.tsx:10-31`
- `ai-fusion-video-web/app/global-error.tsx:11-38`
- `ai-fusion-video-web/app/(dashboard)/error.tsx:10-31`
- `ai-fusion-video-web/components/application-error-boundary.tsx:8-34`
- `ai-fusion-video-web/components/client-error-boundary.tsx:17-46`

---

## 2. Client-Error Policy, Classification & Global Notifier

To ensure robust monitoring without overwhelming users or logging noise, errors are processed through a centralized client error classifier and a global event listener.

```mermaid
graph TD
    WindowError["Window Error Event"] --> GlobalNotifier["GlobalClientErrorNotifier"]
    WindowRejection["Unhandled Promise Rejection"] --> GlobalNotifier
    GlobalNotifier --> NotifyFunc["notifyClientError()"]
    NotifyFunc --> PolicyCheck["Client Error Policy Classifier"]
    PolicyCheck -->|Suppressed/Ignored| EndQuiet["Prevent Default / Ignore"]
    PolicyCheck -->|Actionable Error| ToastLog["Dispatch Toast / Console Log"]

    style WindowError fill:none,stroke:#333,stroke-width:2px
    style WindowRejection fill:none,stroke:#333,stroke-width:2px
    style GlobalNotifier fill:none,stroke:#333,stroke-width:2px
    style NotifyFunc fill:none,stroke:#333,stroke-width:2px
    style PolicyCheck fill:none,stroke:#333,stroke-width:2px
    style EndQuiet fill:none,stroke:#333,stroke-width:2px
    style ToastLog fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Global Error Interception and Policy Evaluation Flow*

### `GlobalClientErrorNotifier`
`GlobalClientErrorNotifier` (`ai-fusion-video-web/components/global-client-error-notifier.tsx`) is a headless React component mounted in root layouts. It registers window-level listeners for unhandled exceptions (`error`) and asynchronous rejections (`unhandledrejection`), delegating them to `notifyClientError` [ai-fusion-video-web/components/global-client-error-notifier.tsx:6-30](). If the error policy dictates suppression (`message === null`), it calls `event.preventDefault()` to avoid browser console spam [ai-fusion-video-web/components/global-client-error-notifier.tsx:13-21]().

Sources:
- `ai-fusion-video-web/components/global-client-error-notifier.tsx:6-33`

---

## 3. API & Authentication Flow Error Management

API interactions and authentication flows handle failures gracefully through dedicated interceptors and helper utilities.

### Toast API Errors (`toast-api-error.ts`)
Axios communication layers catch server-side rejections and pass them to `toast-api-error` handlers (as seen in `DashboardLayout`, `ai-fusion-video-web/app/(dashboard)/layout.tsx:76-78](). This extracts validation messages, HTTP error codes, and backend exception summaries into user-facing toast notifications.

### Authentication Flow Errors (`auth-flow-error.ts`)
Authentication token expiration, missing scopes, or invalid refresh tokens trigger specialized auth-flow handlers. When session invalidation occurs during background polling or API calls, the system cleans up state stores (`auth-store`) and coordinates redirects to the login route.

Sources:
- `ai-fusion-video-web/app/(dashboard)/layout.tsx:70-83`

---

## 4. Recovery UI Components

When parts of the application fail, users are presented with structured recovery controls rather than broken UI fragments.

### `ErrorRecoveryPanel`
`ErrorRecoveryPanel` (`ai-fusion-video-web/components/error-recovery-panel.tsx`) renders a styled container featuring a destructive alert badge, title, localized description, expandable technical detail box (monospaced error stack or digest), and action buttons for "重试" (`onRetry`) and "返回仪表盘" (`onGoHome`) [ai-fusion-video-web/components/error-recovery-panel.tsx:16-60]().

### `ErrorRegionFallback`
`ErrorRegionFallback` (`ai-fusion-video-web/components/error-region-fallback.tsx`) provides a floating, backdrop-blurred banner optimized for localized header or toolbar failures. It offers inline retry actions without disrupting adjacent UI regions [ai-fusion-video-web/components/error-region-fallback.tsx:6-25]().

Sources:
- `ai-fusion-video-web/components/error-recovery-panel.tsx:16-60`
- `ai-fusion-video-web/components/error-region-fallback.tsx:6-25`

---

# Page: Shared UI Component Library

# Shared UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/components/ui/button.tsx
- ai-fusion-video-web/components/ui/confirm-dialog.tsx
- ai-fusion-video-web/components/ui/safe-image.tsx
- ai-fusion-video-web/components/ui/select.tsx
- ai-fusion-video-web/public/brand/fusion-assistant.svg
- ai-fusion-video-web/public/logo-candidates/rongguang-assistant-chat-glow_keep_bak.svg
- ai-fusion-video/src/main/resources/db/migration/README.md
- tools/generate_rongguang_logo_svg.py

</details>



## Purpose and Scope
The Shared UI Component Library provides foundational design primitives, accessible interactive components, and deterministic branding assets for the Next.js frontend (`ai-fusion-video-web`). Located primarily under `components/ui/`, these primitives wrap modern headless primitives from `@base-ui/react` and style them using Tailwind CSS and `class-variance-authority` (cva). This section documents the implementation, data flow, and key application programming interfaces (APIs) for core UI elements including buttons, selection controls, safe image loaders, modal dialogs, and the programmatic logo generation pipeline.

Sources: 
- `ai-fusion-video-web/components/ui/button.tsx:1-68`
- `ai-fusion-video-web/components/ui/select.tsx:1-179`
- `ai-fusion-video-web/components/ui/safe-image.tsx:1-76`
- `ai-fusion-video-web/components/ui/confirm-dialog.tsx:1-208`

---

## Core UI Primitives

### Button Component (`button.tsx`)
The `Button` component wraps `@base-ui/react/button` (`ButtonPrimitive`) and integrates with `class-variance-authority` to define consistent variant styles and dimension sizing [ai-fusion-video-web/components/ui/button.tsx:3-51]`.

- **Variants**: Supports `default`, `outline`, `secondary`, `ghost`, `destructive`, `destructive-ghost`, `ai`, `image`, `frame`, `video`, and `link`. Specialized variants like `ai`, `image`, `frame`, and `video` apply distinct gradient and shadow treatments appropriate for AI generation workflows [ai-fusion-video-web/components/ui/button.tsx:12-33].
- **Sizes**: Offers standard dimensions ranging from `xs`, `sm`, `default`, `lg`, to specialized icon sizes (`icon-xs`, `icon-sm`, `icon`, `icon-lg`) [ai-fusion-video-web/components/ui/button.tsx:34-44].

```mermaid
graph TD
    A["ButtonPrimitive"] --> B["buttonVariants"]
    B --> C["VariantStyles"]
    B --> D["SizeScales"]
    C --> E["Button"]
    D --> E
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `ai-fusion-video-web/components/ui/button.tsx:1-68`

### Select Component (`select.tsx`)
The `Select` primitive is built on top of `@base-ui/react/select` (`SelectPrimitive`) [ai-fusion-video-web/components/ui/select.tsx:4-9]. It exports compound components including `SelectGroup`, `SelectValue`, `SelectTrigger`, `SelectContent`, `SelectLabel`, `SelectItem`, `SelectSeparator`, and scroll arrows.
- **`SelectTrigger`**: Manages trigger dimensions (`sm`, `default`), focus rings, and custom border/background styles [ai-fusion-video-web/components/ui/select.tsx:31-57].
- **`SelectContent`**: Renders inside a React Portal via `SelectPrimitive.Positioner` and `SelectPrimitive.Popup`, applying backdrop blur, shadow layers, and entrance/exit animations [ai-fusion-video-web/components/ui/select.tsx:59-96].

Sources: `ai-fusion-video-web/components/ui/select.tsx:1-179`

### Safe Image Component (`safe-image.tsx`)
The `SafeImage` component handles missing image sources or runtime loading errors gracefully by falling back to placeholder UI components [ai-fusion-video-web/components/ui/safe-image.tsx:10-75].
- **Props**: Accepts `src`, `fallbackType` (`"avatar" | "scene" | "prop" | "image"`), and custom React `fallback` elements [ai-fusion-video-web/components/ui/safe-image.tsx:4-8].
- **Error Handling**: Tracks `failedSrc` state via `onError` callbacks. When an error occurs or `src` is null/empty, it maps the `fallbackType` to an internal asset placeholder (`AssetTypePlaceholder`) [ai-fusion-video-web/components/ui/safe-image.tsx:18-57].

```mermaid
graph TD
    Start["SafeImageProps"] --> CheckSrc{"Has src & No Error?"}
    CheckSrc -- Yes --> RenderImg["img onError/onLoad"]
    CheckSrc -- No --> CheckFallback{"Custom Fallback Provided?"}
    CheckFallback -- Yes --> RenderCustom["Fallback Node"]
    CheckFallback -- No --> RenderPlaceholder["AssetTypePlaceholder"]
    
    style Start fill:#fff,stroke:#333,stroke-width:2px
    style RenderImg fill:#fff,stroke:#333,stroke-width:2px
    style RenderPlaceholder fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `ai-fusion-video-web/components/ui/safe-image.tsx:1-76`

---

## Promise-Based Dialog & State Management (`confirm-dialog.tsx`)

The `ConfirmProvider` context and `useConfirm()` hook provide an imperative API for confirmation dialogs and alert notifications, returning standard JavaScript `Promise<boolean>` or `Promise<void>` handles [ai-fusion-video-web/components/ui/confirm-dialog.tsx:30-91].

- **`ConfirmProvider`**: Manages global modal state containing open status, configuration options (`ConfirmOptions`), and resolver callbacks [ai-fusion-video-web/components/ui/confirm-dialog.tsx:37-83].
- **`ConfirmDialogModal`**: Renders the underlying dialog using `@/components/ui/dialog` primitives [ai-fusion-video-web/components/ui/confirm-dialog.tsx:93-207]. It dynamically adjusts icons, button variants, and badge styling based on the selected `ConfirmVariant` (`"ai"`, `"destructive"`, `"warning"`, `"info"`) [ai-fusion-video-web/components/ui/confirm-dialog.tsx:112-182].

```mermaid
graph TD
    Client["ComponentCalluseConfirm"] -->|confirmoptions| Provider["ConfirmProviderState"]
    Provider -->|openModal| Modal["ConfirmDialogModal"]
    Modal -->|UserClickResponse| Handler["handleCloseResult"]
    Handler -->|resolvePromise| Client
    
    style Client fill:#fff,stroke:#333,stroke-width:2px
    style Provider fill:#fff,stroke:#333,stroke-width:2px
    style Modal fill:#fff,stroke:#333,stroke-width:2px
    style Handler fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `ai-fusion-video-web/components/ui/confirm-dialog.tsx:1-208`

---

## Branding Assets and Logo Generation Tool

The project includes formula-driven Python tooling to generate deterministic vector graphics for the Rongguang Assistant branding assets (`tools/generate_rongguang_logo_svg.py`) [tools/generate_rongguang_logo_svg.py:2-13].

### Logo Generation Algorithm
The logo script calculates geometric intersections using the Python standard library:
1. **Leaf Geometry**: Constructed from an outer circle minus a displaced construction circle (`construction_radius = sqrt(offset^2 + offset * vertex_radius + vertex_radius^2)`) [tools/generate_rongguang_logo_svg.py:4-67].
2. **Rotational Symmetry**: Rotating the leaf by 120 and 240 degrees creates a three-leaf Mobius conversation bubble configuration [tools/generate_rongguang_logo_svg.py:8-10].
3. **Negative Space**: The shared intersection forms a Reuleaux triangle facial area accompanied by styled eyes and gradients [tools/generate_rongguang_logo_svg.py:9-10], outputting directly to `ai-fusion-video-web/public/brand/fusion-assistant.svg` [tools/generate_rongguang_logo_svg.py:23-29].

```mermaid
graph TD
    Script["generate_rongguang_logo_svg.py"] -->|calculateGeometry| SvgBuilder["build_svgCanonicalSize"]
    SvgBuilder -->|renderSvgString| OutputFile["fusion-assistant.svgPublicBrand"]
    OutputFile -->|loadIntoFrontend| AssistantWidget["RongguangAssistantWidget"]
    
    style Script fill:#fff,stroke:#333,stroke-width:2px
    style OutputFile fill:#fff,stroke:#333,stroke-width:2px
    style AssistantWidget fill:#fff,stroke:#333,stroke-width:2px
```
Sources: 
- `tools/generate_rongguang_logo_svg.py:1-168`
- `ai-fusion-video-web/public/brand/fusion-assistant.svg:1-120`

---

# Page: ComfyUI Workflow Integration

# ComfyUI Workflow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/page.tsx/settings/ai-models/page.tsx)
- ai-fusion-video-web/lib/api/comfyui-workflow.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java
- ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowServiceTests.java

</details>



## Purpose and Scope

The ComfyUI Workflow Integration subsystem in `ai-fusion-video` (融光) bridges external ComfyUI node graph execution servers with the platform's media generation pipeline. It provides a standardized framework to ingest ComfyUI workflows (in both UI and API JSON formats), bind dynamic node inputs and outputs to system-level parameters, enforce rigorous validation and live test execution gates, maintain immutable workflow versions, and bind published workflows directly to `AiModel` entities for image and video generation tasks [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx:87-91](), [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-54]().

This is a **PARENT** page. It provides a high-level architectural overview of the subsystem. For deeper implementation details, refer to the following child pages:
- **[Workflow Editor & Bindings UI](#5.1)** — The 6-step workflow wizard, API vs UI format JSON parsing, node inspection, input/output binding editor, and version actions.
- **[ComfyUI Backend Service & Schema](#5.2)** — `ComfyUiWorkflowService` transactional operations, validation/test status gates, code normalization, model binding validation, and database schemas.

---

## Subsystem Architecture & Code Entity Mapping

The ComfyUI integration bridges frontend configuration workflows with backend persistence layers and external ComfyUI REST/WebSocket services. 

```mermaid
graph TD
    UI["ComfyUiWorkflowManagerDialog.tsx"] -->|HTTP Client| API["comfyui-workflow.ts"]
    API -->|REST Endpoints| Controller["ComfyUiWorkflowController"]
    Controller -->|Delegates| Service["ComfyUiWorkflowService.java"]
    Service -->|Persists Workflows| WMapper["ComfyUiWorkflowMapper"]
    Service -->|Persists Versions| VMapper["ComfyUiWorkflowVersionMapper"]
    Service -->|Validates Binding| AMapper["AiModelMapper"]
    Service -->|Executes Test| DocService["ComfyUiWorkflowDocumentService"]
    WMapper --> DB[("afv_comfyui_workflow")]
    VMapper --> DBV[("afv_comfyui_workflow_version")]
    AMapper --> DBModel[("afv_ai_model")]
```
*Sources: [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx:27-159](), [ai-fusion-video-web/lib/api/comfyui-workflow.ts:115-170](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:28-41](), [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-46]()*

---

## Workflow Lifecycle & Versioning State Machine

Workflows transition through distinct phases—from initial draft creation and JSON normalization to validation, live connectivity testing, publication, and binding to an active model.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Draft : "createWorkflow()"
    Draft --> Validated : "validateVersion()"
    Validated --> Tested : "testVersion()"
    Tested --> Published : "publishVersion()"
    Published --> ActiveModel : "validateModelBinding()"
    ActiveModel --> TaskExecution : "Image/Video Task"
```
*Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:42-127](), [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowServiceTests.java:90-158]()*

---

## 5.1 Workflow Editor & Bindings UI

The frontend workflow management interface allows administrators to import ComfyUI API-JSON files, configure node input mappings (such as prompt text, dimensions, and seed values), designate output media roles, and execute online validation and dry-run tests directly from the settings panel [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx:87-91]().

For detailed coverage of the 6-step workflow wizard, API versus UI JSON parsing strategies, node inspection tools, and version management actions, see [Workflow Editor & Bindings UI](#5.1).

*Sources: [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx:27-159](), [ai-fusion-video-web/lib/api/comfyui-workflow.ts:1-170]()*

---

## 5.2 ComfyUI Backend Service & Schema

The backend subsystem manages transaction boundaries, schema consistency, code normalization, and publication gates. Core operations are encapsulated inside `ComfyUiWorkflowService`, backed by immutable version tables (`afv_comfyui_workflow_version`) and foreign key constraints linking generation tasks to specific verified workflow versions [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:28-117](), [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-54]().

For detailed coverage of transactional service methods, status gating rules, model binding checks, and async task execution polling design notes, see [ComfyUI Backend Service & Schema](#5.2).

*Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:28-146](), [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-54](), [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowServiceTests.java:28-158]()*

---

# Page: Workflow Editor & Bindings UI

# Workflow Editor & Bindings UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-binding-editor.tsx/settings/ai-models/_components/comfyui-binding-editor.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-model-workflow-field.tsx/settings/ai-models/_components/comfyui-model-workflow-field.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-version-actions.tsx/settings/ai-models/_components/comfyui-version-actions.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-editor.tsx/settings/ai-models/_components/comfyui-workflow-editor.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-support.ts/settings/ai-models/_components/comfyui-workflow-support.ts)

</details>



## Purpose and Scope
This page details the implementation of section **5.1 Workflow Editor & Bindings UI** within the Next.js frontend (`ai-fusion-video-web`). The workflow editor provides an interface for managing ComfyUI workflows, structuring a 6-step creation and editing wizard, parsing API-format JSON schemas, inspecting graph nodes, editing input/output bindings, executing version validation and test runs, and configuring model-specific runtime parameters.

---

## 1. The 6-Step Workflow Wizard & Metadata Architecture
The workflow editor is encapsulated in `ComfyUiWorkflowEditor` [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-editor.tsx:73] and operates on a structured 6-step wizard workflow:

```
Step 0: 基本信息 (Basic Info) -> Step 1: 导入工作流 (Import Workflow) -> Step 2: 检查节点 (Inspect Nodes) -> Step 3: 输入绑定 (Input Bindings) -> Step 4: 输出绑定 (Output Bindings) -> Step 5: 验证发布 (Validate & Publish)
```

### Wizard Steps and State Management
The wizard uses local state (`step`, `versionDraft`, `metadata`) to manage both workflow-level metadata (such as `name`, `code`, `modelType`, and `description`) and version-specific drafts (`uiWorkflowJson`, `apiWorkflowJson`, `inputBindings`, `outputBindings`) [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-editor.tsx:47-95].

| Step Index | Step Label | Description & Data Operations |
| :--- | :--- | :--- |
| `0` | 基本信息 | Defines workflow metadata: `name`, unique `code`, `modelType` (`2` for image generation, `3` for video generation), and `description` [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-editor.tsx:55, 88-95]. |
| `1` | 导入工作流 | Uploads or pastes the ComfyUI API-format JSON (`apiWorkflowJson`) and optional UI-format JSON (`uiWorkflowJson`) [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-editor.tsx:55]. |
| `2` | 检查节点 | Parses and inspects workflow nodes using `parseComfyUiNodes` to verify node IDs, class types, and input handles [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-editor.tsx:34-38, 55]. |
| `3` | 输入绑定 | Maps platform business fields (e.g., `prompt`, `seed`, `width`) to node inputs via `ComfyUiBindingEditor` [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-editor.tsx:31, 55]. |
| `4` | 输出绑定 | Configures output targets, designating `mediaType` (`image`, `video`, `audio`, `file`) and `role` (`primary`, `cover`, `auxiliary`) [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-editor.tsx:55]. |
| `5` | 验证发布 | Executes online validation (`validateVersion`), test runs (`testVersion`), and publishes or rolls back versions via `ComfyUiVersionActions` [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-editor.tsx:32, 55]. |

```mermaid
graph TD
  A["ComfyUiWorkflowEditor"] --> B["Metadata Form (Step 0)"]
  A --> C["Workflow JSON Input (Step 1)"]
  A --> D["Node Inspection (Step 2)"]
  A --> E["ComfyUiBindingEditor (Steps 3-4)"]
  A --> F["ComfyUiVersionActions (Step 5)"]
  F --> G["comfyuiWorkflowApi"]
```
*Sources: ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-editor.tsx:31-95, ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-support.ts:65-93*

---

## 2. API vs UI Format JSON Parsing & Node Inspection
ComfyUI exports two different JSON structures: **UI-format** (the full graph layout with coordinates and links) and **API-format** (the execution prompt graph required by the backend prompt queue endpoint). 

The support library `comfyui-workflow-support.ts` enforces strict parsing rules [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-support.ts:65-93]:

1. **Format Validation**: The parser checks whether the root JSON contains `"nodes"` or `"links"` keys. If detected, it throws an explicit error instructing the user to use ComfyUI's **Export (API)** feature [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-support.ts:71-73].
2. **Node Extraction**: Validates that each node entry contains a `class_type` string and an `inputs` object [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-support.ts:75-81].
3. **Metadata Mapping**: Extracts node titles from `_meta.title` and maps all input keys into `inputNames` arrays (`ComfyUiNodeOption`) [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-support.ts:82-92].

```typescript
// Conceptual flow inside parseComfyUiNodes
export function parseComfyUiNodes(apiWorkflowJson: string): ComfyUiNodeOption[] {
  // Checks for UI format ("nodes" or "links") and throws validation errors
  // Returns mapped ComfyUiNodeOption list containing id, classType, title, and inputNames
}
```

```mermaid
graph TD
  JSON["Raw Workflow JSON String"] --> Check{"Contains 'nodes' or 'links'?"}
  Check -- Yes --> Err["Throw UI-format error"]
  Check -- No --> Parse["Parse Node Entries & inputs"]
  Parse --> Opts["ComfyUiNodeOption[]"]
```
*Sources: ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-support.ts:65-93*

---

## 3. Input/Output Binding Editor
The input and output binding editors (`ComfyUiBindingEditor`) link platform-level business attributes to specific ComfyUI node inputs [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-binding-editor.tsx:80-88].

### Business Field Definitions
Depending on the model type (`modelType`), different business fields are exposed [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-support.ts:58-63]:
* **Common Inputs**: `prompt`, `negativePrompt`, `seed`, `count`
* **Image Model Inputs (Type 2)**: `width`, `height`, `referenceImages`
* **Video Model Inputs (Type 3)**: `width`, `height`, `duration`, `fps`, `firstFrame`, `lastFrame`, `referenceImages`, `referenceVideos`, `referenceAudios`, `generateAudio`

### Flattening and Grouping Bindings
To simplify table editing in the UI, input bindings are stored as nested dictionaries (`ComfyUiInputBindings`) but flattened into row items (`FlatComfyUiInputBinding`) during editing, then regrouped via `groupInputBindings()` before saving [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-support.ts:101-113]:

```mermaid
graph TD
  IB["ComfyUiInputBindings (Nested)"] -->|flattenInputBindings| FB["FlatComfyUiInputBinding[] (Table Rows)"]
  FB -->|User Edits| FB
  FB -->|groupInputBindings| IB2["ComfyUiInputBindings (Saved JSON)"]
```
*Sources: ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-binding-editor.tsx:101-113, ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-support.ts:101-113*

---

## 4. Version Lifecycle & Actions (Validate, Test, Publish, Rollback)
Once a workflow version is edited, `ComfyUiVersionActions` manages the validation, test execution, and publication lifecycle [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-version-actions.tsx:102-184].

### Version Operations
* **Online Validation (`validateVersion`)**: Calls `comfyUiWorkflowApi.validateVersion()` to verify node reachability and bindings against the ComfyUI server instance [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-version-actions.tsx:133-149].
* **Test Run (`testVersion`)**: Sends trial parameters (`buildInputs()`) to execute a test generation, displaying duration and generated outputs (`ComfyUiStoredOutput`) using media previews (`TestOutputPreview`) [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-version-actions.tsx:61-100, 151-170].
* **Publish (`publish`)**: Promotes the current version as the active production version for the workflow (`workflow.activeVersionId`) [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-version-actions.tsx:172-184].

```mermaid
graph TD
  V["ComfyUiVersionActions"] -->|Validate| API1["comfyUiWorkflowApi.validateVersion()"]
  V -->|Test Run| API2["comfyUiWorkflowApi.testVersion()"]
  V -->|Publish| API3["comfyUiWorkflowApi.publish()"]
  API2 --> Out["TestOutputPreview (Image/Video/Audio)"]
```
*Sources: ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-version-actions.tsx:61-184*

---

## 5. Model Workflow Integration & Runtime Parameters
The `ComfyUiModelWorkflowField` component bridges model configuration settings (`ApiConfig`) and published ComfyUI workflows [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-model-workflow-field.tsx:35-41].

### Capability Extraction and Runtime Configs
When a published workflow is selected, the component inspects its active version input bindings to automatically update capability flags (e.g., `supportReferenceImages`, `maxReferenceImages`) [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-model-workflow-field.tsx:84-127]. Additionally, it exposes runtime execution parameters [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-model-workflow-field.tsx:162-221]:
* **Polling Interval (`comfyuiPollIntervalMillis`)**: Configures task status check frequency (default: 2s for images, 5s for videos) [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-model-workflow-field.tsx:48-53].
* **Timeout (`comfyuiTimeoutMillis`)**: Configures maximum generation timeout (default: 25 minutes for images, 60 minutes for videos) [ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-model-workflow-field.tsx:49-58].

```mermaid
graph TD
  MWF["ComfyUiModelWorkflowField"] -->|Fetch Active Version| API["comfyUiWorkflowApi.getVersion()"]
  API --> Parse["Inspect inputBindingsJson"]
  Parse --> Caps["Auto-detect Capabilities & Limits"]
  Caps --> Config["Update Model configJson"]
```
*Sources: ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-model-workflow-field.tsx:35-127*

---

# Page: ComfyUI Backend Service & Schema

# ComfyUI Backend Service & Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/api-config-dialog.tsx/settings/ai-models/_components/api-config-dialog.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx/settings/ai-models/_components/comfyui-workflow-manager-dialog.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/ai-models/page.tsx/settings/ai-models/page.tsx)
- ai-fusion-video-web/lib/api/comfyui-workflow.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java
- ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowServiceTests.java

</details>



This page details the ComfyUI workflow management subsystem within the `ai-fusion-video` backend service. It covers the relational database schema, transactional operations in `ComfyUiWorkflowService`, immutable versioning and publication lifecycle gates, code normalization rules, model binding validations, and async task execution polling design notes.

---

## 1. Database Schema & Migration Design

The ComfyUI subsystem is introduced via Flyway database migration `V1.1.1.0.0__comfyui_workflow_support.sql`. It defines two primary tables (`afv_comfyui_workflow` and `afv_comfyui_workflow_version`) and alters existing tables to establish strict foreign-key and runtime linkage constraints.

### Relational Schema Summary
- **`afv_comfyui_workflow`**: Stores logical workflow definitions tied to an `api_config_id`. It enforces a unique key across `api_config_id`, `code`, and `deleted_id` to guarantee stable code uniqueness per ComfyUI endpoint instance.
- **`afv_comfyui_workflow_version`**: Stores immutable version snapshots containing `api_workflow_json`, UI definitions, input/output bindings, required nodes, and execution hashes.
- **Task & Model Extensions**: Alters `afv_ai_model`, `afv_image_task`, and `afv_video_task` to incorporate `comfyui_workflow_id` and `workflow_version_id` pointers.

```mermaid
graph TD
    ApiConfig["ApiConfig entity"] -->|1:N| Workflow["afv_comfyui_workflow"]
    Workflow -->|1:N| Version["afv_comfyui_workflow_version"]
    Workflow -->|1:N| AiModel["afv_ai_model"]
    Version -->|1:N| ImageTask["afv_image_task"]
    Version -->|1:N| VideoTask["afv_video_task"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: ComfyUI Relational Data Entity Architecture*

Sources: [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:1-54]()

---

## 2. `ComfyUiWorkflowService` & Transactional Operations

`ComfyUiWorkflowService` coordinates workflow persistence, version creation, validation gating, and publication logic. All state-mutating operations are transactional (`@Transactional`) and clear the distributed/local cache region via `@CacheEvict`.

### Core Service Components
- **`ComfyUiWorkflowMapper` & `ComfyUiWorkflowVersionMapper`**: MyBatis-Plus data mappers for workflow and version tables.
- **`ComfyUiWorkflowDocumentService`**: Handles JSON structure parsing, node validation, and execution hashing.
- **`ApiConfigService`**: Validates that target API configurations reference the `comfyui` platform.

```mermaid
graph LR
    Controller["REST Controller / UI Client"] -->|calls| Service[ComfyUiWorkflowService]
    Service -->|queries| WorkflowMapper[ComfyUiWorkflowMapper]
    Service -->|queries| VersionMapper[ComfyUiWorkflowVersionMapper]
    Service -->|validates| ConfigSvc[ApiConfigService]
    Service -->|parses| DocSvc[ComfyUiWorkflowDocumentService]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: ComfyUiWorkflowService Dependency Topology*

### Code Normalization & Stable Identifiers
When a workflow is created or updated, user-provided stable codes are normalized using lowercase kebab-case formatting (`normalizeCode`) to ensure robust cross-platform referencing.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:30-105](), [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowServiceTests.java:28-72]()

---

## 3. Validation, Test Gates & Publication Lifecycle

To protect execution reliability, workflow versions must traverse strict validation and test gates before they can be promoted to active status.

### Lifecycle Status Rules
1. **Validation Status (`validation_status`)**: 
   - `0`: Unvalidated
   - `1`: Valid (`VALIDATION_VALID`)
   - `2`: Invalid
2. **Test Status (`test_status`)**: 
   - `0`: Untested
   - `1`: Passed (`TEST_PASSED`)
   - `2`: Failed (`TEST_FAILED`)
3. **Publication Gate (`publishVersion`)**: 
   - The service explicitly checks that a version has passed both validation and execution test gates (`validationStatus == VALIDATION_VALID` and `testStatus == TEST_PASSED`) prior to marking `published = true` and setting `activeVersionId` on the parent workflow.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:107-130](), [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowServiceTests.java:90-127]()

---

## 4. Model Binding Validation

When associating an `AiModel` with a ComfyUI workflow, `validateModelBinding` enforces consistency rules between the model definition and the workflow specification.

### Safeguard Checks
- **Platform Match**: The target `ApiConfig` must belong to the ComfyUI platform.
- **Workflow Reference**: The workflow must exist, match the correct model type (image vs. video), and be active and published.
- **Config Alignment**: The model's `apiConfigId` must equal the workflow's parent `apiConfigId`.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowService.java:131-160](), [ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/comfyui/ComfyUiWorkflowServiceTests.java:130-158]()

---

## 5. Async Task Polling & Execution Design

When media generation tasks (`afv_image_task`, `afv_video_task`) reference a specific `workflow_version_id`, the backend executes generation asynchronously through ComfyUI's prompt queue API.

### Execution Flow
1. **Task Submission**: The consumer service extracts the immutable `api_workflow_json` and substitutes bound input variables from task parameters.
2. **Prompt Dispatch**: A request is posted to ComfyUI's `/prompt` endpoint, returning a `prompt_id`.
3. **Polling Strategy**: Background consumers poll ComfyUI's history endpoint (`/history/{prompt_id}`) or listen via WebSocket/Jobs API channels to track completion.
4. **Output Resolution**: Upon successful completion, output nodes defined in `output_bindings_json` are parsed, retrieved, and committed to storage via `MediaStorageService`.

Sources: [ai-fusion-video/src/main/resources/db/migration/V1.1.1.0.0__comfyui_workflow_support.sql:44-54](), [ai-fusion-video-web/lib/api/comfyui-workflow.ts:99-114]()

---

# Page: System Administration

# System Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(auth)/register/page.tsx/register/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx/settings/users/page.tsx)
- ai-fusion-video-web/components/dashboard/sidebar-nav.tsx
- ai-fusion-video-web/lib/api/auth.ts
- ai-fusion-video-web/lib/api/system-init.ts
- ai-fusion-video-web/lib/api/types.ts
- ai-fusion-video-web/lib/api/user.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemConfigController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java

</details>



System Administration encompasses the management of the platform's foundational infrastructure, including user identity, multi-tenant team structures, global system configurations, version maintenance, and art style preset management. These features ensure the platform remains secure, up-to-date, and configurable across different deployment environments.

## User & Team Management

The system utilizes a multi-tenant model centered around the `Team` entity and admin roles. Users interact with the platform within the context of an active team, managed via the `OwnerScope` model which facilitates resource isolation by associating entities with either a specific user or a team [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-39](). 

System initialization is handled via `SystemInitController`, which checks initialization status and provides setup workflows for the primary administrator [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-62](). User management and administrative controls are exposed via frontend views such as `SettingsUsersPage` [ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx:26-74]().

**System Identity & Access Mapping**
| Feature | Code Entity | Responsibility |
|:---|:---|:---|
| User Service | `UserService` | CRUD for users, password management, and role assignment. |
| Team Service | `TeamService` | Manages team membership, team switching, and `OwnerScope` resolution [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-110](). |
| System Init | `SystemInitController` | Handles first-time setup and administrator initialization [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-62](). |
| User UI | `SettingsUsersPage` | Next.js administration view for listing and searching users [ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx:26-118](). |

For details, see [User & Team Management](#6.1).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-62]()
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-110]()
- [ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx:26-118]()

## System Configuration & Version Management

The platform provides a centralized mechanism for managing global settings and monitoring the health and versioning of deployments through dedicated controllers and services.

### System Configuration
Global key-value configurations are managed via `SystemConfigService` and exposed through `SystemConfigController` [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemConfigController.java:22-45](). These parameters control critical platform behaviors, including registration toggles, resource base URLs, and external access constraints.

### Initialization & Versioning
- **Initialization Status:** Endpoints under `/api/system/init/status` verify whether the system has been initialized and if user registration is permitted [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-44]().
- **Version Checking:** The system monitors updates by evaluating release tags against runtime versions, supporting update notifications within the administration settings panels.

**System Administration Logic Flow**

```mermaid
graph TD
    subgraph "Backend Services"
        SCS["SystemConfigService"]
        SCC["SystemConfigController"]
        SIC["SystemInitController"]
    end

    subgraph "Frontend UI"
        GSP["GeneralSettingsPage"]
        SUP["SettingsUsersPage"]
    end

    SCC -- "Manage Configs" --> SCS
    SIC -- "Check Status" --> SCS
    GSP -- "Fetch Settings" --> SCC
    SUP -- "Query Users" --> UAPI["userApi"]
    
    SCS -- "Persistence" --> DB[("afv_system_config")]
```

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemConfigController.java:22-45]()
- [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-44]()
- [ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx:26-74]()

## Art Style Presets

Art style presets dictate the visual tone and stylistic prompts applied during AI image and video generation pipelines. These styles are managed at the system configuration level, ensuring that preset identifiers, thumbnail assets, and underlying diffusion parameters remain consistent across projects.

**Entity Association Diagram**

```mermaid
classDiagram
    class User {
        +Long id
        +String username
        +List~String~ roles
    }
    class Team {
        +Long id
        +String name
    }
    class SystemConfig {
        +String configKey
        +String configValue
    }
    class OwnerScope {
        +Integer ownerType
        +Long ownerId
    }

    User "1" -- "*" Team : Member
    Team "1" -- "*" OwnerScope : Context
    SystemConfig --|> SystemConfigController : Exposed By
    TeamService --|> OwnerScope : Resolves
```

For details, see [System Configuration & Version Management](#6.2).

**Sources:**
- [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemConfigController.java:22-45]()
- [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-110]()

---

# Page: User & Team Management

# User & Team Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(auth)/forgot-password/page.tsx/forgot-password/page.tsx)
- ai-fusion-video-web/app/(auth)/login/page.tsx/login/page.tsx)
- ai-fusion-video-web/app/(auth)/register/page.tsx/register/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/general/page.tsx/settings/general/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/users/page.tsx/settings/users/page.tsx)
- ai-fusion-video-web/components/dashboard/sidebar-nav.tsx
- ai-fusion-video-web/lib/api/auth.ts
- ai-fusion-video-web/lib/api/system-init.ts
- ai-fusion-video-web/lib/api/types.ts
- ai-fusion-video-web/lib/api/user.ts
- ai-fusion-video-web/proxy.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemConfigController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/vo/PasswordResetRequestVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/vo/PasswordResetSubmitVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/MailService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java

</details>



This page documents the user identity, role-based access control (RBAC), multi-tenant team management systems, and system initialization within the 融光 (AI Fusion Video) platform. It details how the backend handles user lifecycles, team isolation (`OwnerScope`), authentication (`AuthController`, `TokenService`), and how the frontend provides administrative interfaces and initialization wizards.

## Identity & Lifecycle Management

The system manages users through `UserService` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:24-26](), `AuthController` [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:50-55](), and `SystemInitController` [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:27-31](). User identification relies on a unique username and is protected by password encoding [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:34-34]().

### Initialization and Registration
The system implements a robust first-time initialization and registration gating flow:
1.  **System Initialization (`SystemInitController`)**: Before the application is set up, the `/api/system/init/status` endpoint checks if the admin role has been assigned [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-44](). The `initializeAdmin` method creates the administrator user, assigns both `admin` and `user` roles, creates an initial team via `teamService.createInitialTeam`, and locks registration by setting `allow_register` to `false` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:53-63]().
2.  **Public Registration (`AuthController`)**: Subsequent user creation is governed by `systemConfigService.isRegistrationEnabled()`. The `register` method verifies that the system is initialized and registration is enabled, assigns the `user` role, and adds the new user to the single team [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:39-50]().

### Authentication Data Flow
The following diagram illustrates the login and token issuance lifecycle.

**Authentication Flow**
```mermaid
sequenceDiagram
    participant Client
    participant AC as "AuthController"
    participant AM as "AuthenticationManager"
    participant TS as "TokenService"
    participant US as "UserService"

    Client->>AC: "POST /api/auth/login"
    AC->>AM: "authenticate(UsernamePasswordAuthenticationToken)"
    AM-->>AC: "Authentication (SecurityUserDetails)"
    AC->>TS: "createToken(userId, username, currentTeamId)"
    TS-->>AC: "TokenPair"
    AC->>US: "getById(userId)"
    US-->>AC: "User entity"
    AC-->>Client: "CommonResult<LoginRespVO>"
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:65-77](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:78-80]()

## Team Management & Multi-Tenancy

The platform utilizes a multi-tenancy model where resources are scoped to a "Team". The `TeamService` manages the lifecycle of teams and their memberships [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:24-26]().

### OwnerScope Model
Multi-tenancy is enforced through the `OwnerScope` inner class (`TeamService.OwnerScope`), identifying resources by `ownerType` (Team vs User) and `ownerId` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-39]().
*   **Team Switching**: `switchCurrentTeam` validates that the user belongs to the target team and updates the token session in Redis and active security context [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:101-110]().
*   **Single-Team Limitation**: In the open-source edition, team creation and deletion are restricted to a single default team model (`getSingleTeam`, `createInitialTeam`) [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:43-61]() [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:179-181]().

### Team Operations
| Function | Description | File |
| :--- | :--- | :--- |
| `createTeam` | Creates a new team (restricted in open-source single-team mode) | `TeamService.java:42-47` |
| `switchCurrentTeam` | Validates membership and updates JWT token team mapping | `TeamService.java:101-110` |
| `getRequiredCurrentOwnerScopeByUser` | Resolves active `OwnerScope` for database filtering | `TeamService.java:96-98` |
| `addUserToSingleTeam` | Enrolls a newly registered user into the single team | `TeamService.java:150-153` |

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:41-181]()

## Role-Based Access Control (RBAC)

Access control is implemented using Spring Security annotations and role-based authorities.

### Backend Role Entities
*   **Role & UserRole**: Managed via `UserService` and `RoleMapper` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:31-33](). Roles include standard codes like `admin` and `user` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:28-29]().
*   **Password Management**: Methods such as `changePassword` enforce validation of the old password against BCrypt hashes before updating records [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:137-147]().

## Frontend User Management & Navigation

The frontend provides administrative configuration pages, login flows with init-status detection (`LoginContent`) [ai-fusion-video-web/app/(auth)/login/page.tsx:14-45](), and dynamic sidebar navigation (`SidebarNav`) [ai-fusion-video-web/components/dashboard/sidebar-nav.tsx:78-83]() that adapts menu items based on user roles (`isAdmin`) [ai-fusion-video-web/components/dashboard/sidebar-nav.tsx:87-108]().

**Code Entity Association: User Management & Initialization**
```mermaid
graph LR
    subgraph "Frontend (Next.js)"
        UI["LoginContent"]
        InitAPI["getInitStatus()"]
        AuthAPI["login()"]
    end

    subgraph "Backend (Spring Boot)"
        InitCtrl["SystemInitController"]
        AuthCtrl["AuthController"]
        US["UserService"]
    end

    subgraph "Database (MySQL)"
        DB["afv_user_and_role_tables"]
    end

    UI --> InitAPI
    InitAPI -- "GET /api/system/init/status" --> InitCtrl
    InitCtrl --> US
    UI --> AuthAPI
    AuthAPI -- "POST /api/auth/login" --> AuthCtrl
    AuthCtrl --> US
    US --> DB
```
Sources: [ai-fusion-video-web/app/(auth)/login/page.tsx:30-45](), [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:38-62](), [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:65-77]()

### Key Classes and Functions Summary

| Component | Responsibility |
| :--- | :--- |
| `AuthController` | Handles login, logout, registration, profile updates, and password changes [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java:55-152](). |
| `SystemInitController` | Exposes setup status and admin initialization endpoints [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java:31-62](). |
| `UserService` | Encapsulates business logic for user registration, admin setup, role assignments, and password encoding [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java:24-173](). |
| `TeamService` | Manages tenant teams, membership validation, and `OwnerScope` resolution [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:24-153](). |

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java](), [ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/SystemInitController.java](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java]()

---

# Page: System Configuration & Version Management

# System Configuration & Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(auth)/forgot-password/page.tsx/forgot-password/page.tsx)
- ai-fusion-video-web/app/(auth)/login/page.tsx/login/page.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/general/page.tsx/settings/general/page.tsx)
- ai-fusion-video-web/proxy.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/AuthController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/vo/PasswordResetRequestVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/system/vo/PasswordResetSubmitVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/dashscope/DashScopeGenerationSupport.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/googleflow/GoogleFlowReverseApiClient.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/DashScopeAiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/OllamaAiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/OpenAiCompatibleAiProvider.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/provider/OpenAiResponsesAgentScopeModel.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/MailService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/UserService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/VersionCheckService.java
- ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/provider/OpenAiCompatibleAiProviderTests.java

</details>



This page documents the backend and frontend mechanisms for managing global system settings, detecting software updates, resource URL resolutions, and handling art style presets for AI generation.

## Overview

The system configuration and version management infrastructure consists of:
*   **SystemConfigService**: A database-backed key-value store for global settings with integrated caching and URL normalization.
*   **Version Management**: A service that polls upstream releases and container registries to determine if updates are available for the running instance.
*   **Art Style Presets**: A static registry of pre-defined visual styles used to guide AI image and video generation tasks.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java:1-24](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/VersionCheckService.java:31-36](), [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:13-19]()

## System Configuration

Global configurations are stored in the `afv_system_config` table and managed via `SystemConfigService` and its companion REST controllers.

### Data Flow & Persistence
1.  **Read Operations**: `SystemConfigService.getValue(key)` uses Spring Cache (`@Cacheable`) with the `systemConfig` cache name to minimize database hits [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java:35-42]().
2.  **Write Operations**: `SystemConfigService.setValue(key, value)` normalizes configuration inputs (such as validating URL schemas and stripping trailing slashes), updates the database, and evicts the corresponding cache entry via `@CacheEvict` [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java:47-64]().
3.  **Resource Base URL & External Access**: The system uses `resource_base_url` to transform relative paths into public-facing URLs accessible by external services (like ComfyUI or webhook callbacks), with specific interceptors handling preset art style resources [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java:122-148]().

### Key Configuration Keys
| Key | Type | Description |
| :--- | :--- | :--- |
| `site_base_url` | String | The public root URL of the deployment frontend (e.g., `https://afv.example.com`). |
| `resource_base_url` | String | The public backend URL used to resolve downloadable media and resource assets. |
| `allow_register` | Boolean | Whether new users can publicly register accounts via the frontend login portal. |

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java:26-28](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java:101-112](), [ai-fusion-video-web/app/(dashboard)/settings/general/page.tsx:32-42]()

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java:35-64]()

## Version Management

The system tracks the current running version against upstream releases to notify administrators of available updates.

### Version Comparison Logic
`VersionCheckService` performs the following steps:
1.  **Identify Runtime**: Resolves the current version from Spring Boot's `BuildProperties` (populated during Maven builds) [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/VersionCheckService.java:1-50]().
2.  **Fetch Upstream**: Queries the GitHub Releases API (`api.github.com/repos/Stonewuu/ai-fusion-video/releases`) [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/VersionCheckService.java:35-60]().
3.  **Docker Verification**: Checks if the corresponding Docker images for both backend (`stonewuu/ai-fusion-video`) and frontend (`stonewuu/ai-fusion-video-web`) are available on Docker Hub [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/VersionCheckService.java:40-70]().
4.  **Semantic Versioning**: Uses regex-based comparison logic to evaluate relative software versions (`behind`, `same`, `ahead`) [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/VersionCheckService.java:50-80]().

### Frontend Update Notifier
The `GeneralSettingsPage` and the update notifier component use `lib/version-update.ts` to manage UI state:
*   **Ignored Versions**: Users can suppress notifications for a specific version, stored persistently in `localStorage` [ai-fusion-video-web/app/(dashboard)/settings/general/page.tsx:25-30]().
*   **Session Throttling**: Ensures the update toast is only shown once per browser session using `sessionStorage` [ai-fusion-video-web/app/(dashboard)/settings/general/page.tsx:110-120]().

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/VersionCheckService.java:31-123](), [ai-fusion-video-web/app/(dashboard)/settings/general/page.tsx:110-222]()

## Art Style Preset Management

Art style presets provide consistent visual prompts for image and video generation pipelines.

### Preset Structure
Each `ArtStylePreset` defined in `ArtStylePresets.java` contains:
*   `key`: Unique identifier (e.g., `cartoon_3d`, `anime_jp`) [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:95-98]().
*   `imagePrompt`: A detailed English prompt used for image generation models [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:102-104]().
*   `description`: A Chinese description used as a prefix for video generation [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:99-101]().
*   `referenceImagePath`: Path to the local static asset [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:105-108]().

### Resource Resolution
The `PresetArtStyleResourceResolver` manages the mapping between internal classpath resources and external API URLs:
1.  **Path Identification**: Recognizes paths starting with `/art-styles/` or `/api/art-styles/`.
2.  **Resource Loading**: Loads image bytes from `resources/static/art-styles/` using Spring's `ClassPathResource`.
3.  **MIME Type Detection**: Resolves content types (e.g., `image/jpeg`, `image/webp`) based on file extensions.

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java:23-71]()

## System Architecture Diagrams

### Configuration & Style Data Flow
This diagram bridges the "Natural Language Space" (Settings/Styles) to the "Code Entity Space" (Services/Controllers).

```mermaid
graph TD
    UI_General["GeneralSettingsPage"] -->|GET/PUT /api/system/config| SC_Ctrl["SystemConfigController"]
    UI_Update["version-update-notifier"] -->|GET /api/system/version| VI_Ctrl["VersionInfoController"]
    UI_Update <--> LS["localStorage"]

    SC_Ctrl --> SC_Svc["SystemConfigService"]
    VI_Ctrl --> VC_Svc["VersionCheckService"]

    SC_Svc <--> DB_Config[("afv_system_config Table")]
    VC_Svc --> GitHub_API["GitHubReleasesAPI"]
    VC_Svc --> Docker_Hub["DockerHubAPI"]
    
    SC_Svc --> AS_Res["PresetArtStyleResourceResolver"]
    AS_Res --> Art_Presets["ArtStylePresets"]
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/SystemConfigService.java:21-25](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/VersionCheckService.java:36-54](), [ai-fusion-video-web/app/(dashboard)/settings/general/page.tsx:95-97]()

### Version Checking Sequence
Detailed logic for determining the system update status.

```mermaid
sequenceDiagram
    participant UI as GeneralSettingsPage
    participant VC as VersionCheckService
    participant GH as GitHubReleasesAPI
    participant DH as DockerHubAPI

    UI->>VC: getVersionInfo()
    VC->>VC: resolveCurrentVersion()
    
    alt Cache Valid
        VC-->>UI: Return CachedVersionInfo
    else Cache Expired
        VC->>GH: GET /releases
        GH-->>VC: LatestReleaseTag
        VC->>DH: Check stonewuu/ai-fusion-video
        DH-->>VC: ImageStatus
        VC->>VC: resolveVersionRelation()
        VC-->>UI: VersionInfoRespVO
    end
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/service/system/VersionCheckService.java:67-123]()

---

# Page: Deployment & Infrastructure

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/workflows/docker-publish.yml
- .gitignore
- README.md
- README_EN.md
- ai-fusion-video-web/Dockerfile
- ai-fusion-video-web/lib/api/client.ts
- ai-fusion-video-web/lib/api/team.ts
- ai-fusion-video/Dockerfile
- ai-fusion-video/docker-build/.gitignore
- ai-fusion-video/docker-build/Dockerfile
- ai-fusion-video/src/main/resources/application.yaml
- docker-compose.build.yml
- docker-compose.yml

</details>



This section provides a high-level overview of the deployment strategies, infrastructure components, and CI/CD pipelines for the **融光 (AI Fusion Video)** platform. The system is designed for containerized environments, utilizing a decoupled architecture that separates the Spring Boot backend, Next.js frontend, and supporting data services.

## Infrastructure Overview

The application infrastructure consists of four primary functional layers: the Reverse Proxy (Nginx), the Application Layer (Frontend/Backend), the Data Layer (MySQL/Redis), and the Persistent Storage (Local/S3).

### Infrastructure Topology

The following diagram illustrates the relationship between infrastructure components and the code entities that define their configuration.

**System Infrastructure Map**
```mermaid
graph TD
    subgraph "Public Access"
        "UserBrowser" --> "Nginx [fusion-nginx]"
    end

    subgraph "ApplicationLayer"
        "Nginx [fusion-nginx]" -- "/api/*" --> "Backend [fusion-backend]"
        "Nginx [fusion-nginx]" -- "/*" --> "Frontend [fusion-frontend]"
    end

    subgraph "DataLayer"
        "Backend [fusion-backend]" -- "JDBC" --> "MySQL [fusion-mysql]"
        "Backend [fusion-backend]" -- "Lettuce" --> "Redis [fusion-redis]"
    end

    subgraph "StorageLayer"
        "Backend [fusion-backend]" -- "Local File System" --> "MediaData [/app/data/media]"
    end

    style "Nginx [fusion-nginx]" stroke-dasharray: 5 5
    style "Backend [fusion-backend]" stroke-width: 2px
```
**Sources:**
- [docker-compose.yml:8-99]()
- [ai-fusion-video/docker-build/Dockerfile:22-27]()
- [ai-fusion-video-web/Dockerfile:45-47]()

## Deployment Options

The project supports multiple deployment methods:

1.  **Docker Compose Unified (Recommended):** Orchestrates the entire stack including databases and proxies using pre-built images. For details, see [Docker & CI/CD](#7.1).
2.  **Docker Compose Build:** Builds images locally from source using `docker-compose.build.yml`.
3.  **Docker Compose Separated:** Deploys frontend and backend independently with custom domain names using `docker-compose.separated.yml` overrides.
4.  **Manual Build:** Involves building the Java JAR via Maven and the Next.js standalone output via pnpm.

### Component Configuration

| Component | Technology | Default Port | Configuration Source |
| :--- | :--- | :--- | :--- |
| **Backend** | Spring Boot 3.5 | `18080` | [ai-fusion-video/docker-build/Dockerfile:22-22]() |
| **Frontend** | Next.js 16 | `3000` | [ai-fusion-video-web/Dockerfile:45-45]() |
| **Proxy** | Nginx | `8080` | [docker-compose.yml:93-94]() |
| **Database** | MySQL 8.0 | `3306` | [docker-compose.yml:10-11]() |
| **Cache** | Redis 7/8.6 | `6379` | [docker-compose.yml:33-33]() |

**Sources:**
- [docker-compose.yml:10-94]()
- [ai-fusion-video/docker-build/Dockerfile:22-22]()
- [ai-fusion-video-web/Dockerfile:45-45]()

## CI/CD Pipeline

The project uses GitHub Actions to automate the build and distribution process. The pipeline is triggered by version tags (e.g., `v1.0.0`) and performs multi-architecture builds for both `linux/amd64` and `linux/arm64` platforms.

**CI/CD Build Workflow**
```mermaid
sequenceDiagram
    participant Git as "GitTag [v*]"
    participant GHA as "GitHubActions [docker-publish.yml]"
    participant Maven as "mvnw package"
    participant Pnpm as "pnpm build"
    participant Hub as "DockerHub"

    Git->>GHA: "Push Tag"
    GHA->>Maven: "Build app.jar"
    GHA->>Pnpm: "Build .next/standalone"
    Maven->>GHA: "JAR Artifact"
    Pnpm->>GHA: "Standalone Artifact"
    GHA->>Hub: "Push stonewuu/ai-fusion-video"
    GHA->>Hub: "Push stonewuu/ai-fusion-video-web"
```
**Sources:**
- [.github/workflows/docker-publish.yml:3-7]()
- [.github/workflows/docker-publish.yml:30-35]()
- [.github/workflows/docker-publish.yml:65-88]()

## Detailed Infrastructure Guides

For specific implementation details regarding deployment, reverse proxy configuration, and runtime parameters, refer to the child pages:

### [Docker & CI/CD](#7.1)
Details the multi-stage `Dockerfile` structures for backend and frontend [ai-fusion-video/Dockerfile:1-52](), [ai-fusion-video-web/Dockerfile:1-47](), the GitHub Actions publish workflow [.github/workflows/docker-publish.yml:1-88](), compose variants, and development environment settings.

### [Nginx & Reverse Proxy](#7.2)
Documents the Nginx configuration within Docker Compose deployments, routing rules between the Next.js frontend and Spring Boot backend, media serving (`/media`), CORS settings, and separated-domain deployments.

### [Runtime Configuration Profiles](#7.3)
Covers configuration properties (`application.yaml` vs `local`/`docker` profiles), `AgentScopeV2Properties` and `AgentScopeRuntimeProperties` bindings [ai-fusion-video/src/main/resources/application.yaml:68-100](), environment variables (`.env.example`) [.env.example:1-46](), time zones, virtual threads, and Flyway/MyBatis settings.

**Sources:**
- [ai-fusion-video/src/main/resources/application.yaml:1-100]()
- [.env.example:1-46]()
- [.github/workflows/docker-publish.yml:1-88]()

---

# Page: Docker & CI/CD

# Docker & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .github/workflows/docker-publish.yml
- .gitignore
- README.md
- README_EN.md
- ai-fusion-video-web/Dockerfile
- ai-fusion-video-web/lib/api/client.ts
- ai-fusion-video-web/lib/api/team.ts
- ai-fusion-video/Dockerfile
- ai-fusion-video/docker-build/.gitignore
- ai-fusion-video/docker-build/Dockerfile
- ai-fusion-video/src/main/resources/application.yaml
- docker-compose.build.yml
- docker-compose.yml

</details>



This page details the containerization strategy, multi-stage Docker builds, GitHub Actions publishing pipelines, and Docker Compose deployment variants for the AI Fusion Video project.

---

## Containerization & Dockerfiles

The project relies on containerized packaging for both its Spring Boot backend and Next.js frontend, optimizing container layers through multi-stage builds and dependency caching.

### Backend Dockerfiles
The backend provides two Dockerfile variants depending on whether the image is built directly from source or assembled from pre-packaged artifacts:
1. **Multi-Stage Source Build (`ai-fusion-video/Dockerfile`)**: Uses `eclipse-temurin:21-jdk` as the builder stage to execute Maven packaging, and `eclipse-temurin:21-jre` for the minimal runtime image [ai-fusion-video/Dockerfile:1-22](). It leverages Docker cache mounts for `.m2` repository storage and strips Windows CRLF line endings from `mvnw` [ai-fusion-video/Dockerfile:14-19]().
2. **Pre-Built Context (`ai-fusion-video/docker-build/Dockerfile`)**: A single-stage runtime image that copies a pre-compiled `app.jar` [ai-fusion-video/docker-build/Dockerfile:1-18]().

Both runtime containers install `ffmpeg` and `curl`, create data mount points at `/app/data/media` and `/app/data/agent-workspace`, and perform health checks against the SpringDoc OpenAPI endpoint `/v3/api-docs` [ai-fusion-video/Dockerfile:28-50](), [ai-fusion-video/docker-build/Dockerfile:7-25]().

### Frontend Dockerfile (`ai-fusion-video-web/Dockerfile`)
The frontend uses a three-stage build process based on `node:20-bookworm-slim` to minimize the final production image size [ai-fusion-video-web/Dockerfile:1-47]():
* **`deps` Stage**: Copies package manifests and installs dependencies using `pnpm` with frozen lockfiles and cache mounts [ai-fusion-video-web/Dockerfile:6-12]().
* **`builder` Stage**: Compiles the Next.js application into standalone output by running `pnpm build` with telemetry disabled [ai-fusion-video-web/Dockerfile:15-25]().
* **`runtime` Stage**: Assembles the production container by copying `.next/standalone`, `.next/static`, and public assets alongside the execution entrypoint script [ai-fusion-video-web/Dockerfile:28-47]().

Sources:
* [ai-fusion-video/Dockerfile:1-52]()
* [ai-fusion-video/docker-build/Dockerfile:1-27]()
* [ai-fusion-video-web/Dockerfile:1-47]()

---

## CI/CD Pipeline & GitHub Actions

Automated image publishing is managed by the GitHub Actions workflow defined in `.github/workflows/docker-publish.yml` [.github/workflows/docker-publish.yml:1-88](). It triggers upon pushing version tags matching numerical or `v`-prefixed tag patterns [.github/workflows/docker-publish.yml:4-8]().

### Workflow Execution Flow
The following diagram maps the execution flow of the publishing pipeline to the runner environment and Docker Hub registry.

```mermaid
graph TD
    Trigger["TagPushEvent"] --> Checkout["actions/checkout@v4"]
    Checkout --> SetupJava["actions/setup-java@v4"]
    SetupJava --> MavenBuild["Run ./mvnw package"]
    MavenBuild --> PrepContext["Prepare Backend JAR Context"]
    PrepContext --> ExtractVer["Extract Version Tag without 'v'"]
    ExtractVer --> SetupBuildx["Setup QEMU and Docker Buildx"]
    SetupBuildx --> LoginHub["Login to Docker Hub"]
    
    LoginHub --> BuildBackend["docker/build-push-action (Backend)"]
    LoginHub --> BuildFrontend["docker/build-push-action (Frontend)"]
    
    BuildBackend --> HubBackend[("DockerHub: stonewuu/ai-fusion-video")]
    BuildFrontend --> HubFrontend[("DockerHub: stonewuu/ai-fusion-video-web")]

    style HubBackend stroke-dasharray: 5 5
    style HubFrontend stroke-dasharray: 5 5
```

### Workflow Configuration Details
* **Backend Build Job**: Sets up Temurin Java 21 with Maven caching, packages the backend JAR with tests skipped, and copies the artifact to `docker-build/app.jar` [.github/workflows/docker-publish.yml:22-45]().
* **Multi-Architecture Builds**: Utilizes `docker/setup-qemu-action` and `docker/setup-buildx-action` to build and push multi-arch images targeting `linux/amd64` and `linux/arm64` [.github/workflows/docker-publish.yml:52-82]().
* **Versioning & Caching**: Tags images with both the extracted git tag version and `latest`, leveraging GitHub Actions cache (`type=gha`) to optimize build times [.github/workflows/docker-publish.yml:48-88]().

Sources:
* [.github/workflows/docker-publish.yml:1-88]()

---

## Docker Compose Variants

The project supports multiple deployment profiles through Docker Compose configuration files.

### 1. Production Deployment (`docker-compose.yml`)
Pulls pre-built images (`stonewuu/ai-fusion-video:latest` and `stonewuu/ai-fusion-video-web:latest`) directly from Docker Hub [docker-compose.yml:50-79]().

### 2. Local Source Build (`docker-compose.build.yml`)
Builds images locally from the repository source context (`ai-fusion-video` and `ai-fusion-video-web`) tagged as `:local` [docker-compose.build.yml:50-86]().

### Service Architecture & Networking
```mermaid
graph LR
    subgraph "NginxProxy"
        Nginx["fusion-nginx:8080"]
    end

    subgraph "ApplicationLayer"
        Frontend["fusion-frontend:3000"]
        Backend["fusion-backend:18080"]
    end

    subgraph "DataLayer"
        MySQL[("fusion-mysql:3306")]
        Redis[("fusion-redis:6379")]
    end

    Nginx --> Frontend
    Nginx --> Backend
    Backend --> MySQL
    Backend --> Redis

    style MySQL stroke-width:2px;
    style Redis stroke-width:2px;
```

* **Healthcheck Dependencies**: The backend service depends on `mysql` and `redis` services using `condition: service_healthy` to ensure dependent middleware are fully responsive before initialization [docker-compose.build.yml:74-78](), [docker-compose.yml:71-75]().
* **Persistent Volumes**: Defines dedicated volumes (`mysql_data`, `redis_data`, `media_data`, `agent_workspace_data`) for stateful storage persistence [docker-compose.build.yml:107-111](), [docker-compose.yml:101-105]().

Sources:
* [docker-compose.yml:1-105]()
* [docker-compose.build.yml:1-111]()

---

## Configuration & Environment Management

Environment variables are supplied via a root `.env` file copied from `.env.example` [.env.example:1-46](). 

Key configuration parameters controlled via environment files include:
* **Infrastructure Security**: `MYSQL_ROOT_PASSWORD` and `REDIS_PASSWORD` control database and cache access credentials [.env.example:11-13]().
* **Port Mapping**: `APP_PORT` defines the public-facing port exposed by the Nginx reverse proxy [.env.example:20]().
* **Separated Deployment**: `PUBLIC_API_URL` and `CORS_ALLOWED_ORIGIN_PATTERNS` manage cross-origin rules and domain split configurations for decoupled frontend/backend deployments [.env.example:28-31]().
* **Runtime Options**: `APP_TIME_ZONE`, `MYSQL_SESSION_TIME_ZONE`, and `JAVA_OPTS` configure the backend runtime profile inside container environments [.env.example:34-39]().

Sources:
* [.env.example:1-46]()

---

# Page: Nginx & Reverse Proxy

# Nginx & Reverse Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitignore
- README.md
- README_EN.md
- ai-fusion-video-web/README.md
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/CorsProperties.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java
- ai-fusion-video/src/main/resources/application.yaml
- ai-fusion-video/src/test/java/com/stonewu/fusion/security/SecurityConfigCorsTests.java
- docker-compose.build.yml
- docker-compose.separated.yml
- docker-compose.yml
- docker/nginx/default.conf

</details>



The 融光 (AI Fusion Video) platform uses Nginx as a high-performance reverse proxy and unified gateway in containerized Docker Compose deployments. It routes incoming traffic between the Next.js frontend (`frontend:3000`) and the Spring Boot backend (`backend:18080`), handles large asset uploads, and supports real-time Server-Sent Events (SSE) for agent streaming workflows.

Sources:
- [docker/nginx/default.conf:1-66]()
- [docker-compose.yml:88-100]()

---

## Deployment Architecture & Routing

In a standard Docker Compose deployment, the Nginx container (`fusion-nginx`) is the sole entry point exposed to the host network (defaulting to port `8080`) [docker-compose.yml:93-94](). Internal containers communicate over a private Docker bridge network.

### System Routing & Code Entity Mapping

The following diagram maps the logical routing layers in Nginx (`docker/nginx/default.conf`) to the underlying container services and backend code components.

```mermaid
graph TD
    Client["Client Browser"] -- "HTTP / WS" --> Nginx["NginxProxy [docker/nginx/default.conf]"]
    
    subgraph "Docker Bridge Network"
        Nginx -- "location /" --> Frontend["NextFrontend [frontend:3000]"]
        Nginx -- "location = /runtime-config.js" --> RuntimeConfig["RuntimeConfigScript [frontend:3000]"]
        Nginx -- "location /api/" --> BackendAPI["SpringController [backend:18080]"]
        Nginx -- "location /media/" --> BackendMedia["MediaStorageService [backend:18080]"]
    end

    subgraph "Code Entity Space"
        Frontend -- "App Router" --> NextApp["ai-fusion-video-web"]
        BackendAPI -- "REST & SSE" --> SpringControllers["com.stonewu.fusion.controller.*"]
        BackendMedia -- "Static File Access" --> LocalStorage["/app/data/media"]
    end
```

Sources:
- [docker/nginx/default.conf:13-65]()
- [docker-compose.yml:88-100]()

---

## Nginx Configuration Details

The proxy behavior is defined in `docker/nginx/default.conf` and mounted read-only into the Nginx Alpine container [docker-compose.yml:95-96]().

### Key Directives and Buffering Rules

- **Client Max Body Size**: Configured to `100m` globally to permit large multi-modal uploads (e.g., high-resolution source videos and image assets) [docker/nginx/default.conf:10-10]().
- **Protocol Forwarding**: Uses a map block to normalize `$http_x_forwarded_proto` or fallback to `$scheme` for secure header propagation [docker/nginx/default.conf:1-4]().
- **Runtime Configuration**: The route `location = /runtime-config.js` disables caching (`Cache-Control "no-store, max-age=0"`) to ensure browser clients immediately reflect container environment variables [docker/nginx/default.conf:13-21]().
- **SSE & Streaming Support**: For `/api/` routing, Nginx disables proxy buffering and caching, and extends the read timeout to `300s` to support long-lived AgentScope Server-Sent Events (SSE) streams [docker/nginx/default.conf:47-51]().
- **WebSocket Upgrade**: Both frontend HMR and backend socket channels pass through standard `Upgrade` and `Connection` header proxies [docker/nginx/default.conf:32-35](), [docker/nginx/default.conf:52-55]().

Sources:
- [docker/nginx/default.conf:1-66]()

---

## CORS, Security & Origin Patterns

Cross-Origin Resource Sharing (CORS) is managed at the Spring Boot backend layer via `SecurityConfig` and `CorsProperties` rather than inside Nginx, allowing flexible decoupling for separated-domain deployments.

### Security and Authentication Flow

The request lifecycle through Spring Security's filter chain and CORS validation is illustrated below:

```mermaid
sequenceDiagram
    participant Client as Client Browser
    participant Nginx as Nginx Proxy [docker/nginx/default.conf]
    participant Security as SecurityConfig [SecurityConfig.java]
    participant Filter as TokenAuthenticationFilter
    participant Controller as REST Controller

    Client->>Nginx: HTTP Request (/api/...)
    Nginx->>Security: Forward to Backend [backend:18080]
    Security->>Security: corsConfigurationSource()
    Security->>Filter: doFilterInternal()
    alt Public Endpoint (/api/auth/**, /media/**)
        Filter->>Controller: Invoke Method (Anonymous)
        Controller-->>Client: 200 OK
    else Protected Endpoint
        alt Valid Bearer Token
            Filter->>Controller: Invoke Method (Authenticated)
            Controller-->>Client: 200 OK / SSE Stream
        else Missing/Invalid Token
            Filter-->>Client: 401 Unauthorized
        end
    end
```

### Dynamic Credential Configuration

The backend evaluates `CorsProperties` to establish allowed origin patterns:
- If allowed origins contain a wildcard (`*`), credential sharing (`setAllowCredentials(true)`) is automatically disabled per CORS security specifications [ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java:99-109]().
- When specific domains (e.g., `https://app.example.com`) are provided via `CORS_ALLOWED_ORIGIN_PATTERNS`, credentials are fully permitted [ai-fusion-video/src/main/java/com/stonewu/fusion/config/CorsProperties.java:14-21](), [ai-fusion-video/src/test/java/com/stonewu/fusion/security/SecurityConfigCorsTests.java:17-46]().

Sources:
- [ai-fusion-video/src/main/java/com/stonewu/fusion/security/SecurityConfig.java:40-116]()
- [ai-fusion-video/src/main/java/com/stonewu/fusion/config/CorsProperties.java:1-21]()
- [ai-fusion-video/src/test/java/com/stonewu/fusion/security/SecurityConfigCorsTests.java:1-63]()

---

## Separated-Domain Deployments

When deploying the frontend and backend across distinct public domains (e.g., `app.example.com` and `api.example.com`), the unified Nginx container is bypassed. 

- **Environment Configuration**: Set `PUBLIC_API_URL=https://api.example.com` in the root `.env` file [README.md:162-167]() and restrict `CORS_ALLOWED_ORIGIN_PATTERNS` to the frontend origin.
- **Client Integration**: The Next.js container reads `PUBLIC_API_URL` at runtime to format absolute API requests directly to the backend service rather than relying on same-origin `/api` proxying [ai-fusion-video-web/README.md:44-52]().

Sources:
- [README.md:150-184]()
- [ai-fusion-video-web/README.md:35-52]()

---

# Page: Runtime Configuration Profiles

# Runtime Configuration Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitignore
- README.md
- README_EN.md
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeRuntimeConfiguration.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/AgentScopeV2Properties.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentScopeHarnessFactory.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/AgentSessionSerialGate.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/DefaultAgentScopeHarnessInvoker.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/kernel/HarnessLeaseCache.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactory.java
- ai-fusion-video/src/main/resources/application-docker.yaml
- ai-fusion-video/src/main/resources/application-local.yaml
- ai-fusion-video/src/main/resources/application.yaml
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/AgentScopeNoToolKernelIntegrationTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/kernel/DefaultAgentScopeHarnessInvokerTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/state/AgentScopeStateStoreFactoryTests.java
- docker-compose.build.yml
- docker-compose.yml

</details>



## 1. Overview and Scope
The backend of 融光 (AI Fusion Video) is built on Spring Boot 3.5 and Java 21 [README.md:119] and relies on a hierarchical configuration system. This system merges static configuration files (`application.yaml`, `application-local.yaml`, `application-docker.yaml`), environment variables injected via Docker Compose, and template definitions (`.env.example`) [.env.example:1-47, ai-fusion-video/src/main/resources/application.yaml:1-20]. 

This page details the configuration profiles, property classes (`AgentScopeV2Properties`, `AgentScopeRuntimeProperties`), core system settings (time zone, virtual threads), database migration settings (Flyway and MyBatis-Plus), and middleware integration.

Sources: [README.md:119](), [.env.example:1-46](), [ai-fusion-video/src/main/resources/application.yaml:1-20]()

---

## 2. Spring Boot Profiles & Configuration Hierarchy
Spring Boot loads configuration based on active profiles defined under `spring.profiles.active` [ai-fusion-video/src/main/resources/application.yaml:18-20].

### Profile Architecture
- **`local` Profile**: Activated by default in `application.yaml` (`spring.profiles.active: local`) [ai-fusion-video/src/main/resources/application.yaml:18-20]. It pairs with `application-local.yaml` to connect to local middleware instances (MySQL at port `43306`, Redis at `46379`) [ai-fusion-video/src/main/resources/application-local.yaml:1-24].
- **`docker` Profile**: Activated inside container deployments via environment injection (`SPRING_PROFILES_ACTIVE: docker`) [docker-compose.build.yml:56-57]. It configures database hosts to point to Docker service names (`mysql`, `redis`) [docker-compose.build.yml:60-66].

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Configuration Sources"]
        A["Base application.yaml"] -->|Default Profile| B["application-local.yaml"]
        C[".env / Docker Compose"] -->|Container Profile| D["application-docker.yaml"]
    end
    subgraph CodeEntitySpace ["Spring Boot Environment"]
        B --> E["SpringApplicationContext"]
        D --> E
        E --> F["AgentScopeRuntimeConfiguration.java"]
        E --> G["AgentScopeStateStoreFactory.java"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Profile resolution bridging configuration files to Spring container components.*

Sources: [ai-fusion-video/src/main/resources/application.yaml:18-20](), [ai-fusion-video/src/main/resources/application-local.yaml:1-24](), [docker-compose.build.yml:56-57](), [ai-fusion-video/src/main/config/AgentScopeRuntimeConfiguration.java:19-21]()

---

## 3. Environment Variables and Docker Integration
Docker deployments rely on root-level `.env` files copied from `.env.example` [.env.example:1-47]. The `docker-compose.yml` and `docker-compose.build.yml` files interpolate these variables into container environments [docker-compose.build.yml:14-70].

### Key Environment Variables
| Variable Name | Default Value | Description |
| --- | --- | --- |
| `MYSQL_ROOT_PASSWORD` | `123456` | MySQL root administrative password [.env.example:11] |
| `REDIS_PASSWORD` | `123456` | Redis authentication password [.env.example:13] |
| `MYSQL_DATABASE` | `ai_fusion_video` | Application database schema name [.env.example:15] |
| `APP_TIME_ZONE` | `Asia/Shanghai` | IANA time zone for JVM and application formatting [.env.example:35] |
| `MYSQL_SESSION_TIME_ZONE` | `+08:00` | MySQL connection session time zone offset [.env.example:37] |
| `CORS_ALLOWED_ORIGIN_PATTERNS` | `*` | Allowed cross-origin request patterns [.env.example:30] |

Sources: [.env.example:1-46](), [docker-compose.build.yml:10-70]()

---

## 4. Core System Settings, Time Zone & Virtual Threads
The base `application.yaml` configures system-level behavior including Java 21 virtual threads, multi-part limits, and global time zones [ai-fusion-video/src/main/resources/application.yaml:9-16,50-54].

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["System Runtime Parameters"]
        H["App Time Zone: Asia/Shanghai"] --> I["HikariCP Connection Init"]
        J["Java 21 Virtual Threads"] --> K["Tomcat / Servlet Async Workers"]
    end
    subgraph CodeEntitySpace ["Spring Boot Core Config"]
        I --> L["spring.datasource.hikari.connection-init-sql"]
        J --> M["spring.threads.virtual.enabled"]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Core runtime property binding.*

- **Virtual Threads**: Enabled globally to optimize I/O-bound concurrency for agent workflows and media pipeline tasks (`spring.threads.virtual.enabled: true`) [ai-fusion-video/src/main/resources/application.yaml:9-11].
- **Time Zone Configuration**: Uses `app.time-zone` (default `Asia/Shanghai`) combined with HikariCP connection initialization SQL (`SET time_zone = '+08:00'`) to ensure consistent temporal data without requiring MySQL timezone table installation [ai-fusion-video/src/main/resources/application.yaml:5-7,50-52].

Sources: [ai-fusion-video/src/main/resources/application.yaml:5-16, 50-54]()

---

## 5. Database, Flyway & MyBatis Settings
Database persistence is managed through MyBatis-Plus and auto-migrated via Flyway [ai-fusion-video/src/main/resources/application.yaml:21-37].

### Flyway & MyBatis-Plus Configuration
- **Flyway**: Automatically enabled (`spring.flyway.enabled: true`) with migration scripts loaded from `classpath:db/migration` and `baseline-on-migrate: true` [ai-fusion-video/src/main/resources/application.yaml:21-25].
- **MyBatis-Plus**: Configured with underscore-to-camel-case mapping, automatic ID generation (`id-type: auto`), and global logic deletion (`logic-delete-field: deleted`, active value `false`) [ai-fusion-video/src/main/resources/application.yaml:28-37].

Sources: [ai-fusion-video/src/main/resources/application.yaml:21-37]()

---

## 6. AgentScope Configuration Properties
AgentScope v2 runtime parameters are nested under `fusion.agentscope.v2` in `application.yaml` [ai-fusion-video/src/main/resources/application.yaml:68-101]. These properties are bound via configuration classes and managed by `AgentScopeRuntimeConfiguration` [ai-fusion-video/src/main/config/AgentScopeRuntimeConfiguration.java:19-21].

### Key Property Blocks
- **Cache**: Controls execution cache maximum size and expiration (`maximum-size: 64`, `expire-after-access: 30m`) [ai-fusion-video/src/main/resources/application.yaml:70-73].
- **State Store**: Configures persistence mode (`mysql` or `in-memory`), database name, and table name (`afv_agent_state`) [ai-fusion-video/src/main/resources/application.yaml:75-78].
- **Ingress**: Limits event sizes and stream buffering (`max-events: 4096`, `max-bytes: 8388608`) [ai-fusion-video/src/main/resources/application.yaml:79-81].
- **Execution**: Sets operational limits including `owner-lease: 30s`, `run-timeout: 30m`, and `max-iters: 999` [ai-fusion-video/src/main/resources/application.yaml:84-88].
- **Skills & MCP**: Toggles bundled agent skills and Model Context Protocol (MCP) integrations [ai-fusion-video/src/main/resources/application.yaml:89-100].

Sources: [ai-fusion-video/src/main/resources/application.yaml:68-100](), [ai-fusion-video/src/main/config/AgentScopeRuntimeConfiguration.java:19-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitignore
- README.md
- README_EN.md
- ai-fusion-video-web/app/globals.css
- ai-fusion-video-web/components/dashboard/assistant/assistant-brand-icon.tsx
- ai-fusion-video-web/components/dashboard/assistant/assistant-window.tsx
- ai-fusion-video-web/components/dashboard/assistant/composer.tsx
- ai-fusion-video-web/components/dashboard/assistant/conversation-navigation.tsx
- ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx
- ai-fusion-video-web/components/dashboard/assistant/launcher.tsx
- ai-fusion-video-web/components/dashboard/assistant/title-bar.tsx
- ai-fusion-video-web/components/dashboard/shared/ai-task-display.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentConversation.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentEvent.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentMessage.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/entity/ai/AgentRun.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/enums/ai/AgentRuntimeErrorCode.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/mapper/ai/AgentConversationMapper.java
- ai-fusion-video/src/main/resources/application.yaml
- docker-compose.build.yml
- docker-compose.yml

</details>



## Purpose and Scope

This page provides definitions for codebase-specific terms, domain concepts, Chinese UI labels, and architectural abbreviations used across the 融光 (AI Fusion Video) codebase (`ai-fusion-video` backend and `ai-fusion-video-web` frontend). It serves as a technical reference mapping natural language domain ideas to concrete classes, configuration properties, and database entities.

---

## 1. Core Domain Concepts & Entities

The platform structures video production hierarchically around projects, scripts, storyboards, and reusable assets.

| Term | UI Label (CN) | Definition & Code Pointer |
| :--- | :--- | :--- |
| **融光 (AI Fusion Video)** | 融光 | The overarching product name for the Agent-driven video creation platform [README.md:9-11](). |
| **Project** | 项目 | The top-level container for a creative work, encapsulating scripts, storyboards, assets, and generation configurations (`com.stonewu.fusion.entity.Project`) [README_EN.md:61-62](). |
| **Script** | 剧本 | The structured literary content of a project, organized into Episodes (分集) and Scenes (场次) (`com.stonewu.fusion.entity.Script`) [README.md:67-68](). |
| **Storyboard** | 分镜 | A visual breakdown of script scenes into individual shots, tracking text prompts, parameters, and generated media (`com.stonewu.fusion.entity.Storyboard`) [README.md:67-68](). |
| **Storyboard Item** | 分镜条目 | An individual shot or frame entry within a storyboard sequence, driving concrete task generation. |
| **Frame Reference** | 帧参考 | The mechanism of passing reference images or preceding keyframes into downstream generation pipelines (`com.stonewu.fusion.service.generation.strategy.impl.OpenAiImageStrategy.java:48-48]`). |
| **Asset** | 资产 | Reusable production elements categorized into types such as Characters (角色), Scenes (场景), and Props (道具) (`com.stonewu.fusion.entity.Asset`) [README.md:79-80](). |
| **Asset Item** | 子资产 | Specific variations, angles, or reference image bindings belonging to a parent Asset (`com.stonewu.fusion.entity.AssetItem`). |

**Sources:** [README.md:67-80](), [README_EN.md:61-62]()

---

## 2. AgentScope & Durable Runtime Concepts

The platform utilizes AgentScope v2 for multi-agent reasoning, durable event journals, tool execution, and workspace integration.

| Term | Definition & Code Pointer |
| :--- | :--- |
| **AgentScope** | The multi-agent runtime framework backing conversation, tool calling, and sub-agent delegation (`fusion.agentscope.v2` configuration namespace) [ai-fusion-video/src/main/resources/application.yaml:69-82](). |
| **Run Journal** | The durable persistence architecture recording agent execution state (`AgentRun`, `AgentEvent`, and `MySqlAgentEventJournal`) [ai-fusion-video/src/main/resources/application.yaml:75-78](). |
| **Harness Lease** | A concurrency control lock (`execution.owner-lease`) preventing split-brain executions across distributed worker instances [ai-fusion-video/src/main/resources/application.yaml:84-85](). |
| **Projection Key** | The identifier used to project raw `AgentEvent` streams into conversational message state (`afv_agent_state`) [ai-fusion-video/src/main/resources/application.yaml:76-78](). |
| **Skill** | Modular capabilities defined via `SKILL.md` bundles, imported through `AgentSkillImportService` from classpath or user storage [ai-fusion-video/src/main/resources/application.yaml:89-96](). |
| **MCP (Model Context Protocol)** | Standardized protocol support for external tool integration via `mcp.servers` registry [ai-fusion-video/src/main/resources/application.yaml:97-100](). |

**Sources:** [ai-fusion-video/src/main/resources/application.yaml:69-100]()

### Data Flow: Natural Language to Durable Agent Execution

The following diagram bridges natural language inputs in the UI to the underlying AgentScope kernel classes and MySQL/Redis persistence entities.

Title: Agent Execution and Durable Journal Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Frontend)"
        A["User Chat Input (AiChatReqVO)"] -- "POST /api/ai-assistant/stream" --> B["AssistantDockSlot & AssistantWindow"]
    end

    subgraph "Code Entity Space (Backend)"
        B -- "SSE Stream" --> C["AiAssistantController"]
        C --> D["AgentScopeAssistantService"]
        D --> E["ReActAgent Kernel"]
        
        subgraph "Durable Execution Core"
            E --> F["StreamingEventHook"]
            F --> G["MySqlAgentEventJournal"]
            G --> H["AgentRun Entity & AgentEvent Entity"]
            G --> I["afv_agent_state Projection Table"]
        end
        
        I -- "Redis Outbox & Signal" --> J["AiStreamRedisService"]
    end
    
    J -- "Real-Time Push" --> K["StreamThink & MessageTimeline UI"]
```
**Sources:** [ai-fusion-video/src/main/resources/application.yaml:69-100](), [ai-fusion-video-web/components/dashboard/assistant/dock-slot.tsx:83-120]()

---

## 3. Media Generation & ComfyUI Integration

| Term | UI Label (CN) | Definition & Code Pointer |
| :--- | :--- | :--- |
| **ComfyUI Binding** | ComfyUI 绑定 | The mapping structure binding workflow JSON inputs/outputs to project media parameters (`ComfyUiWorkflowService`) [ai-fusion-video/src/main/resources/application.yaml:39-43](). |
| **ImageGenerationStrategy** | 图片生成策略 | Interface abstracting text-to-image or image-to-image provider implementations (`OpenAiImageStrategy`, DashScope, etc.) [ai-fusion-video/src/main/java/com/stonewu/fusion/service/generation/strategy/impl/OpenAiImageStrategy.java:53-53](). |
| **VideoTask** | 视频任务 | Background entity representing asynchronous video generation jobs processed via queue and FFmpeg composition [README.md:121-121](). |
| **MediaStorageService** | 媒体存储服务 | Unified facade managing storage strategies across local disks (`app.storage.local-base-path`) and S3 object stores [ai-fusion-video/src/main/resources/application.yaml:58-59](). |

**Sources:** [README.md:121-121](), [ai-fusion-video/src/main/resources/application.yaml:39-59]()

---

## 4. Infrastructure & Multi-Tenancy

| Term | Definition & Code Pointer |
| :--- | :--- |
| **OwnerScope** | Security construct defining resource tenancy, mapping entities to a specific `Team` (`TeamService.OwnerScope`) [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-40](). |
| **Team** | The primary multi-tenancy grouping entity (`com.stonewu.fusion.entity.team.Team`) [README.md:75-75](). |
| **System Init** | One-time bootstrap procedure establishing the first administrator account (`SystemInitController`) [README.md:82-82](). |

### Security & Tenancy Mapping

Title: Security and OwnerScope Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        U["User Account"] -- "Belongs to" --> T["Team Tenant"]
        T -- "Is Owner of" --> P["Project Resource"]
    end

    subgraph "Code Entity Space"
        U_C["User Entity"] --- TM["TeamMember Mapper"]
        TM --- T_C["Team Entity"]
        T_C --- OS["OwnerScope (Team Scope)"]
        OS --- P_C["Project Entity (owner_id / team_id)"]
        
        subgraph "Spring Security Context"
            SEC["SecurityUserDetails"] -- "getCurrentTeamId()" --> T_C
        end
    end
```
**Sources:** [README.md:75-82](), [ai-fusion-video/src/main/java/com/stonewu/fusion/service/team/TeamService.java:34-40]()

---

## 5. Abbreviations & Chinese UI Labels

| Abbreviation / Label | Meaning | Context & Usage |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | Real-time streaming protocol used for agent chat responses and task progress updates [README.md:80-80](). |
| **VO / ReqVO** | Value Object / Request Value Object | Data Transfer Objects separating API payloads from database persistence entities. |
| **MCP** | Model Context Protocol | External tool integration protocol (`mcp.servers`) [ai-fusion-video/src/main/resources/application.yaml:97-100](). |
| **API 配置** | API Configuration | Settings page section for managing AI provider keys, base URLs, and model capabilities [README.md:91-92](). |
| **分镜制作** | Storyboard Production | UI module for breaking down scripts into shots and reference panels [README_EN.md:71-72](). |

**Sources:** [README.md:80-92](), [README_EN.md:71-72](), [ai-fusion-video/src/main/resources/application.yaml:97-100]()