<!-- source: DeepWiki mcp.deepwiki.com · repo walkinglabs/learn-harness-engineering · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [CLAUDE.md](CLAUDE.md)
- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/index.md](docs/index.md)
- [package.json](package.json)

</details>



The **Learn Harness Engineering** repository is a project-based curriculum designed to teach the engineering of reliable environments for AI coding agents [README.md:1-5](). While modern LLMs are highly capable, they often fail in real-world engineering tasks due to a lack of structured control, state management, and verification [README.md:46-56](). This repository provides the theoretical framework and hands-on projects to bridge that gap by building a "Harness"—a system of record and control that governs how an agent operates within a codebase [README.md:81-85]().

### Purpose and Scope
The curriculum is built around the "Harness Pattern," which moves away from simple prompt engineering toward designing a complete operating environment for agents [README.md:60-77](). It addresses common failure modes such as context loss in long-running tasks, premature declarations of victory, and lack of runtime observability [README-CN.md:153-159]().

### Core Curriculum Components
The repository is organized into three primary learning paths:
*   **Lectures**: 12 conceptual units covering the diagnostic framework for agent failures and the architectural subsystems of a harness [docs/.vitepress/config.mts:46-60]().
*   **Projects**: 6 progressive hands-on projects where students evolve a personal knowledge base Electron application by adding increasingly sophisticated harness layers [CLAUDE.md:40-49]().
*   **Resource Library**: A collection of copy-ready templates (e.g., `AGENTS.md`, `init.sh`, `feature_list.json`) for immediate application in production projects [README-CN.md:174-191]().

### Curriculum Navigation

The following diagram illustrates how the curriculum transitions from theoretical concepts to practical implementation in the code entity space.

**Curriculum Mapping: Theory to Implementation**
```mermaid
graph TD
    subgraph "Natural Language Space (Theory)"
        [Lecture_02_Definition] --> [Harness_Concept]
        [Lecture_08_Primitives] --> [Feature_Lists]
        [Lecture_12_Clean_State] --> [Session_Handoff]
    end

    subgraph "Code Entity Space (Implementation)"
        [Harness_Concept] -.-> [AGENTS.md]
        [Feature_Lists] -.-> [feature_list.json]
        [Session_Handoff] -.-> [claude-progress.md]
        
        [AGENTS.md] --- [docs/resources/templates/AGENTS.md]
        [feature_list.json] --- [docs/resources/templates/feature_list.json]
        [claude-progress.md] --- [docs/resources/templates/claude-progress.md]
    end

    style [AGENTS.md] stroke-dasharray: 5 5
    style [feature_list.json] stroke-dasharray: 5 5
```
Sources: [docs/.vitepress/config.mts:46-81](), [README.md:81-109](), [CLAUDE.md:56-59]()

---

## Getting Started
The repository uses a standard Node.js environment. To begin, users can run the documentation site locally or explore the project directories. The build pipeline includes automated PDF generation for the entire course and a GitHub Pages deployment workflow [README.md:35-42]().

*   **Key Scripts**: `npm run docs:dev` for the documentation server and `npm run pdf:build` for generating coursebooks [package.json:6-17]().
*   **Deployment**: Managed via `.github/workflows/deploy-pages.yml` [deploy-pages.yml:1-7]().

For details, see [Getting Started](#1.1).

Sources: [package.json:6-17](), [CLAUDE.md:9-28](), [deploy-pages.yml:1-7]()

---

## Repository Structure
The codebase is divided into documentation, reusable skills, and evolutionary projects. The project architecture follows a "Starter/Solution" pattern, where each project builds upon the solution of the previous one [CLAUDE.md:30-39]().

**System Architecture and Repository Layout**
```mermaid
graph LR
    subgraph "Repository Root"
        [docs/] --> [lectures/]
        [docs/] --> [projects/]
        [docs/] --> [resources/]
        [projects/] --> [shared/]
        [projects/] --> [project-NN/]
        [skills/] --> [harness-creator/]
    end

    subgraph "Electron App Architecture"
        [src/main/] --> [IPC_CHANNELS]
        [src/preload/] --> [contextBridge]
        [src/renderer/] --> [React_UI]
        [src/services/] --> [DocumentService]
    end

    [project-NN/] -- "Contains" --> [src/main/]
```
Sources: [CLAUDE.md:30-49](), [docs/.vitepress/config.mts:135-140]()

The `projects/shared/` directory contains the TypeScript/React foundation used across all six project stages [CLAUDE.md:49]().

For details, see [Repository Structure](#1.2).

Sources: [CLAUDE.md:30-49](), [README-CN.md:162-171]()

---

