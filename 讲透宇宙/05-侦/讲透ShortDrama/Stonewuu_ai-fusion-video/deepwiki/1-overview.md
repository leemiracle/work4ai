<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · page 1 Overview · fetched 2026-11-12 -->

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

