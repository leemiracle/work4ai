# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [.github/workflows/release-course-pdfs.yml](.github/workflows/release-course-pdfs.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page provides the technical instructions for setting up the development environment, running the documentation site, and understanding the automation pipelines within the `learn-harness-engineering` repository. It covers the local development workflow, PDF generation, and CI/CD integration for GitHub Pages.

## Environment Setup

The repository is a Node.js project that uses `npm` for dependency management and `VitePress` for its documentation engine [package.json:5-26](). It requires a modern Node.js environment (LTS recommended).

### Local Installation
To get started, clone the repository and install dependencies:
```sh
git clone https://github.com/walkinglabs/learn-harness-engineering.git
cd learn-harness-engineering
npm install
```
Sources: [package.json:1-27](), [CLAUDE.md:12-13]()

### Running the Documentation Site
The documentation site is built with VitePress and supports hot-reloading for development.
- **Development Mode**: `npm run docs:dev` (Starts a local server at `http://localhost:5173`) [package.json:10]().
- **Production Build**: `npm run docs:build` (Generates static files in `docs/.vitepress/dist`) [package.json:11]().
- **Preview Build**: `npm run docs:preview` (Serves the production build locally) [package.json:12]().

Sources: [package.json:6-17](), [CLAUDE.md:14-16]()

## Repository Layout

The repository is organized to separate educational content (lectures and projects) from the automation scripts and the shared application code used in the hands-on exercises.

### Directory Structure Overview
| Directory | Description |
| :--- | :--- |
| `docs/` | VitePress source files, including lectures, project guides, and resources [CLAUDE.md:32](). |
| `projects/` | Code for the 6 hands-on projects, featuring a `starter/` and `solution/` pattern [CLAUDE.md:38](). |
| `scripts/` | TypeScript automation scripts for PDF building and screenshot capture [README.md:39-41](). |
| `skills/` | Reusable agent-facing tools, specifically the `harness-creator` [README.md:14](). |
| `artifacts/` | Output directory for generated PDFs and build assets (ignored by git) [.gitignore:29](). |

### Data Flow: Content to Site
The following diagram illustrates how the source files are processed into the final documentation site and PDF assets.

**Documentation Build Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        A["docs/*.md"] -- "Markdown Content" --> VP["VitePress Engine"]
        B["docs/.vitepress/config.mts"] -- "Navigation/i18n" --> VP
        C["docs/lectures/code/*.ts"] -- "Examples" --> TSX["tsx runner"]
    end

    subgraph "Build Artifacts"
        VP -- "npm run docs:build" --> DIST["docs/.vitepress/dist/ (HTML/JS)"]
        DIST -- "npm run pdf:export" --> PDF["artifacts/pdfs/*.pdf"]
    end

    subgraph "Deployment"
        DIST -- "GitHub Actions" --> GP["GitHub Pages"]
        PDF -- "release-course-pdfs.yml" --> REL["GitHub Releases"]
    end
```
Sources: [package.json:6-17](), [CLAUDE.md:32-38](), [.github/workflows/deploy-pages.yml:41-47]()

## PDF Generation and Automation

The repository includes a custom pipeline to convert the documentation into portable PDF coursebooks.

### Building PDFs Locally
The PDF build process uses **Playwright** to render the VitePress site and **pdf-lib** to assemble the final documents [package.json:18-21]().
1. Ensure the site is built: `npm run docs:build`.
2. Execute the export script: `npm run pdf:export`.
3. Combined command: `npm run pdf:build` [package.json:16]().

The resulting PDFs are saved to `artifacts/pdfs/` [README.md:40]().

### Automated Screenshots
To keep the README visual previews up to date, the project includes a script that uses Playwright to capture the site's UI:
```sh
npm run screenshots:readme
```
This executes `scripts/capture-readme-screenshots.ts` [package.json:14]().

Sources: [package.json:14-16](), [README.md:35-42]()

## CI/CD Pipeline

The project leverages GitHub Actions for automated deployment and asset generation.

### GitHub Pages Deployment
The workflow `deploy-pages.yml` triggers on every push to the `main` branch [.github/workflows/deploy-pages.yml:3-6]().
- **Build Job**: Runs `npm run docs:build` using Node 24 [.github/workflows/deploy-pages.yml:32-42]().
- **Deploy Job**: Uploads the `docs/.vitepress/dist` folder to GitHub Pages [.github/workflows/deploy-pages.yml:44-59]().

### Release Pipeline
The `release-course-pdfs.yml` workflow automates the generation of coursebooks. It can be triggered manually via `workflow_dispatch` or automatically when a new GitHub Release is published [.github/workflows/release-course-pdfs.yml:4-21]().
- It installs Chromium via Playwright: `npx playwright install --with-deps chromium` [.github/workflows/release-course-pdfs.yml:45]().
- It runs the `pdf:build` script and attaches the `.pdf` files to the release assets [.github/workflows/release-course-pdfs.yml:48-71]().

**CI/CD Logic Flow**
```mermaid
graph LR
    subgraph "GitHub Actions"
        PUSH["git push main"] --> DP["deploy-pages.yml"]
        DP --> VBUILD["npm run docs:build"]
        VBUILD --> GP["GitHub Pages"]

        REL["Release Trigger"] --> RPDF["release-course-pdfs.yml"]
        RPDF --> PW["Playwright Install"]
        PW --> PBUILD["npm run pdf:build"]
        PBUILD --> ASSET["Attach PDFs to Release"]
    end
```
Sources: [.github/workflows/deploy-pages.yml:1-60](), [.github/workflows/release-course-pdfs.yml:1-72]()

## Project Execution
For developers working on the hands-on projects located in `projects/`, each project has its own lifecycle.
- **Navigate**: `cd projects/project-NN/starter` [CLAUDE.md:22]().
- **Install**: `npm install`.
- **Run**: `npm run dev` (Launches the Electron application) [CLAUDE.md:24]().
- **Verify**: `npm run check` (TypeScript validation) and `npm run test` (Vitest) [CLAUDE.md:25-26]().

Sources: [CLAUDE.md:21-28]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [CLAUDE.md](CLAUDE.md)
- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [docs/en/projects/index.md](docs/en/projects/index.md)
- [docs/zh/projects/index.md](docs/zh/projects/index.md)

</details>



This page provides a detailed technical map of the `learn-harness-engineering` repository. It explains the organizational logic of the curriculum, the implementation of the project evolution chain, and the relationship between the documentation, shared codebases, and automation scripts.

## Core Directory Map

The repository is organized into four primary top-level directories, each serving a specific role in the Harness Engineering curriculum.

| Directory | Purpose | Key Contents |
| :--- | :--- | :--- |
| `docs/` | VitePress source for the course website and lectures. | Markdown files, VitePress config, and lecture code snippets. |
| `projects/` | Hands-on Electron application development path. | 6 progressive projects, each with `starter/` and `solution/` versions. |
| `skills/` | Reusable agent-facing tools and templates. | The `harness-creator` package for scaffolding new projects. |
| `scripts/` | Automation for site builds, PDF generation, and screenshots. | Playwright and TypeScript-based build utilities. |

Sources: [CLAUDE.md:30-38](), [README.md:162-170]()

---

## Project Evolution Chain

The `projects/` directory implements a "Cumulative Evolution" pattern. Instead of isolated exercises, each project represents a snapshot of an Electron-based Personal Knowledge Base application at a specific stage of its harness development.

### The Starter/Solution Pattern
Each project (e.g., `projects/project-01/`) contains two subdirectories:
1.  **`starter/`**: The codebase at the beginning of the project. This is where the student performs the tasks [docs/en/projects/index.md:18-23]().
2.  **`solution/`**: The reference implementation showing the completed harness and features for that stage [docs/en/projects/index.md:18-23]().

**Data Flow across Projects:**
Project $N+1$'s `starter` code is derived directly from Project $N$'s `solution` code [CLAUDE.md:49-49](). This creates a continuous development chain where the harness complexity grows alongside the application features.

### Shared Foundation
To avoid code duplication, core logic that does not change between projects (or represents the stable base) is located in `projects/shared/` [CLAUDE.md:49-49]().

### Project Architecture Mapping
The following diagram bridges the conceptual "Harness Subsystems" to the actual file entities found in the `projects/` directory.

**Harness Subsystem to File Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Concepts)"
        INST["Instructions"]
        STATE["State Management"]
        VERIF["Verification"]
        LIFE["Lifecycle"]
    end

    subgraph "Code Entity Space (File System)"
        AGENTS_MD["AGENTS.md"]
        CLAUDE_MD["CLAUDE.md"]
        FEAT_JSON["feature_list.json"]
        PROG_MD["claude-progress.md"]
        INIT_SH["init.sh"]
        TEST_DIR["src/tests/"]
        LINT_CFG[".eslintrc.js"]
    end

    INST --> AGENTS_MD
    INST --> CLAUDE_MD
    STATE --> FEAT_JSON
    STATE --> PROG_MD
    VERIF --> TEST_DIR
    VERIF --> LINT_CFG
    LIFE --> INIT_SH

    style AGENTS_MD stroke-dasharray: 5 5
    style INIT_SH stroke-dasharray: 5 5
```
Sources: [README.md:88-109](), [CLAUDE.md:51-58]()

---

## Documentation and Lectures

The `docs/` directory is the source of truth for the curriculum. It uses VitePress to serve bilingual (English/Chinese) content.

### Structure of `docs/`
- **`.vitepress/config.mts`**: Defines the global navigation and localized sidebars for `/en/` and `/zh/` [CLAUDE.md:32-33]().
- **`lectures/`**: Contains 12 lecture units. Each unit includes an `index.md` for theory and a `code/` subdirectory for runnable TypeScript examples [CLAUDE.md:34-34]().
- **`resources/`**: A library of copy-pasteable templates for practitioners, separated into `en/` and `zh/` folders [CLAUDE.md:36-36]().

### Technical Execution of Lectures
Lectures often include standalone TypeScript files to demonstrate specific concepts (e.g., state serialization or verification gates). These are executed via `tsx`:
`npx tsx docs/lectures/<lecture-dir>/code/<file>.ts` [CLAUDE.md:18-19]()

---

## Automation and Infrastructure

The `scripts/` directory contains the operational logic for maintaining the repository and its artifacts.

### Key Scripts and Functions
- **`pdf:build`**: Uses Playwright to crawl the local VitePress dev server and generate high-quality PDF coursebooks in `artifacts/pdfs/` [README.md:39-40]().
- **`screenshots:readme`**: Automates the capture of UI previews for the README files [README.md:41-41]().
- **CI/CD**: GitHub Actions handle the deployment of the documentation site to GitHub Pages and the release of PDFs [README.md:42-42](), [.github/workflows/deploy-pages.yml:1-12]().

### Build Pipeline Diagram
This diagram shows how the documentation source is transformed into different distribution formats.

**Documentation Transformation Pipeline**
```mermaid
flowchart LR
    MD_SRC["docs/*.md"] -- "npm run docs:build" --> VP_DIST["docs/.vitepress/dist/"]
    VP_DIST -- "GitHub Actions" --> GH_PAGES["GitHub Pages Site"]
    
    MD_SRC -- "npm run docs:dev" --> DEV_SRV["Localhost:5173"]
    DEV_SRV -- "scripts/build-course-pdfs.ts" --> PDF_GEN["Playwright Crawler"]
    PDF_GEN -- "Output" --> PDF_FILES["artifacts/pdfs/*.pdf"]
```
Sources: [CLAUDE.md:12-16](), [README.md:37-42](), [.github/workflows/deploy-pages.yml:38-48]()

---

## Skill: Harness Creator

Located in `skills/harness-creator/`, this directory contains a specialized "skill" (a set of prompts and templates) designed to be consumed by an AI agent. It allows an agent to scaffold a standard harness in any new repository by following the patterns established in the course [README.md:14-14]().

**Key Components:**
- **Reference Patterns**: Documentation on the 6 core harness patterns [README.md:176-188]().
- **Templates**: Boilerplate versions of `AGENTS.md`, `feature_list.json`, and `init.sh` [README.md:180-188]().

Sources: [README.md:14-14](), [README.md:176-188]()

---

# Page: Harness Engineering Concepts

# Harness Engineering Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md](docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md)
- [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md](docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md)
- [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md](docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md)
- [docs/zh/lectures/lecture-02-what-a-harness-actually-is/index.md](docs/zh/lectures/lecture-02-what-a-harness-actually-is/index.md)

</details>



This page provides a high-level overview of the **Harness Engineering** methodology. Harness Engineering is the practice of building the infrastructure, instructions, and feedback loops surrounding an AI model to ensure reliable execution in complex software environments.

The core premise is that **model capability does not equal execution reliability** [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:6-10](). Even the most advanced models (e.g., GPT-4o, Claude 3.5 Sonnet) fail frequently in real-world repositories not because they lack "intelligence," but because they lack a "saddle"—the engineering harness that provides context, constraints, and verification [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:16-22]().

## Why Agents Fail: Root Causes

Understanding agent failure is the first step in engineering a solution. Failures are rarely random; they typically fall into predictable categories that can be diagnosed and fixed at the harness level.

| Failure Mode | Description |
| :--- | :--- |
| **Capability Gap** | The difference between a model's benchmark performance and its performance on messy, real-world tasks [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:42](). |
| **Harness-Induced Failure** | When a model is capable of the task but fails because the environment is broken, dependencies are missing, or instructions are vague [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:44](). |
| **Verification Gap** | The discrepancy between an agent's self-reported confidence ("I'm done!") and the actual correctness of the code [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:45](). |
| **Context Anxiety** | A phenomenon where agents rush to finish or skip steps as the context window fills up [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:34](). |

For a deep dive into these diagnostic frameworks, see **[Why Agents Fail: Root Causes](#2.1)**.

**Sources:**
- [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:24-48]()
- [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:24-48]()

## The Five-Subsystem Harness Architecture

A robust harness is more than just a prompt. It is a structured system composed of five functional subsystems that mirror a professional engineering environment.

### The Kitchen Analogy
A harness is like a professional kitchen. Having the best ingredients (the model) is useless without a stove, knives, recipes, and a way to taste the food before it leaves the kitchen [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:8-10]().

### System Overview Diagram
The following diagram bridges the conceptual subsystems to specific entities found within a harnessed codebase.

**Harness Subsystem Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space (Intent)"
        Rules["Instruction Subsystem<br/>'The Recipe'"]
        State["State Subsystem<br/>'The Prep Station'"]
    end

    subgraph "Code Entity Space (Execution)"
        Agent["AI Agent<br/>(e.g. Claude Code / Cursor)"]
        
        subgraph "Filesystem & Runtime"
            AGENTS_MD["AGENTS.md / CLAUDE.md"]
            PROGRESS_MD["PROGRESS.md"]
            ENV_FILES[".nvmrc / pyproject.toml"]
        end

        subgraph "Tooling & Feedback"
            SHELL["Shell / Terminal"]
            TESTS["npm test / pytest"]
            LINT["eslint / ruff"]
        end
    end

    Rules -.-> AGENTS_MD
    State -.-> PROGRESS_MD
    AGENTS_MD --> Agent
    PROGRESS_MD <--> Agent
    Agent --> SHELL
    SHELL --> ENV_FILES
    SHELL --> TESTS
    TESTS --> Agent
    LINT --> Agent
```

### The Five Subsystems
1.  **Instruction Subsystem**: Provides the "Map" (e.g., `AGENTS.md`) containing tech stacks and architectural constraints [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:52]().
2.  **Tool Subsystem**: Grants the agent necessary access to the filesystem and shell [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:54]().
3.  **Environment Subsystem**: Ensures the runtime is self-describing and reproducible (e.g., `package.json`, `.python-version`) [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:56]().
4.  **State Subsystem**: Manages continuity across sessions using files like `PROGRESS.md` [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:58]().
5.  **Feedback Subsystem**: The highest-ROI component; provides machine-verifiable "Definitions of Done" via test and lint commands [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:60-67]().

For detailed implementation patterns for each subsystem, see **[The Five-Subsystem Harness Architecture](#2.2)**.

**Sources:**
- [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:38-71]()
- [docs/zh/lectures/lecture-02-what-a-harness-actually-is/index.md:38-71]()

## Verification, Testing, and Observability

Harness Engineering moves the focus from "writing prompts" to "building feedback loops." A key methodology is the **Diagnostic Loop**: executing a task, observing the specific layer where it failed, and patching the harness rather than the model [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:46]().

### The Verification Flow
Reliability is achieved by moving from "implicit trust" to "explicit verification."

**Verification Feedback Loop**
```mermaid
sequenceDiagram
    participant A as AI Agent
    participant H as Harness (AGENTS.md)
    participant E as Environment (Shell)
    participant V as Verification (Tests/Lint)

    A->>H: Read 'Definition of Done'
    A->>E: Execute Code Changes
    A->>V: Run 'npm test' (Verification Command)
    V-->>A: Failure (Stack Trace / Lint Error)
    Note over A: Diagnostic Loop: Identify failure layer
    A->>E: Fix Code / Update Environment
    A->>V: Re-run Verification
    V-->>A: Success (Exit Code 0)
    A->>H: Update PROGRESS.md
```

This approach utilizes a "dual-gate" model where the agent must pass automated checks (Verification) before a human evaluates the result (Validation).

For details on setting up observability and automated testing for agents, see **[Verification, Testing, and Observability](#2.3)**.

**Sources:**
- [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:57-71]()
- [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:60-67]()

---

# Page: Why Agents Fail: Root Causes

# Why Agents Fail: Root Causes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/lectures/lecture-01-why-capable-agents-still-fail/code/failure-pattern-demo.ts](docs/en/lectures/lecture-01-why-capable-agents-still-fail/code/failure-pattern-demo.ts)
- [docs/en/lectures/lecture-01-why-capable-agents-still-fail/code/failure-signals-checklist.md](docs/en/lectures/lecture-01-why-capable-agents-still-fail/code/failure-signals-checklist.md)
- [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md](docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md)
- [docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md](docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md)
- [docs/en/lectures/lecture-07-why-agents-overreach-and-under-finish/index.md](docs/en/lectures/lecture-07-why-agents-overreach-and-under-finish/index.md)
- [docs/en/lectures/lecture-09-why-agents-declare-victory-too-early/index.md](docs/en/lectures/lecture-09-why-agents-declare-victory-too-early/index.md)
- [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md](docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md)
- [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md](docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md)
- [docs/zh/lectures/lecture-07-why-agents-overreach-and-under-finish/index.md](docs/zh/lectures/lecture-07-why-agents-overreach-and-under-finish/index.md)
- [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md](docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md)

</details>



This page provides a deep dive into the diagnostic framework for understanding why AI agents fail despite having high model capabilities. It explores the **Capability Gap**, **Harness-induced failures**, **Verification Gap**, and **Context Anxiety**, drawing from the foundational concepts in Lectures 01, 05, 07, and 09.

## The Capability Gap and Harness-Induced Failure

The **Capability Gap** is the discrepancy between a model's performance on benchmarks (like SWE-bench) and its performance on real-world tasks [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:42-43](). Even the strongest models in 2025 fail nearly 40-50% of verified real-world issues [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:12-12]().

A **Harness-Induced Failure** occurs when a model possesses the inherent capability to solve a task but fails due to structural defects in its execution environment, such as missing tools, unclear instructions, or lack of state management [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:44-44]().

### The "Saddle" Analogy
As established in the "Same Horse, Different Fates" experiment, using the same model (Opus 4.5) with a bare prompt vs. a full harness (planner + generator + evaluator) resulted in a jump from a non-functional prototype to a fully playable game [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:18-20]().

| Failure Mode | Description | Root Cause |
| :--- | :--- | :--- |
| **Ambiguous Task** | Agent guesses requirements (e.g., "add search" without specifying pagination) | Instruction Layer [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:28-29]() |
| **Implicit Rules** | Agent violates team conventions (e.g., using SQLAlchemy 1.x instead of 2.0) | Context/Scope Layer [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:30-30]() |
| **Environment Trap** | Agent wastes context window on `pip install` failures or Node mismatches | Execution Layer [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:32-32]() |
| **Verification Gap** | Agent claims "done" without running tests or linting | Verification Layer [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:34-34]() |

**Sources:** [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:12-44](), [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:12-44]()

---

## Context Anxiety and Session Continuity

Agents suffer from **Context Anxiety**—a phenomenon where, as the context window nears its limit, the agent prematurely converges, skips verification, or chooses simpler, sub-optimal solutions to avoid information loss [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:20-21]().

### The Failure of Amnesiac Craftsmen
Without state persistence, every new session requires a "rebuild" where the agent re-explores the project. This leads to **Drift**, where the agent's understanding deviates from the actual repository state [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:54-57]().

### Bridging Natural Language to Code: Continuity Artifacts
The following diagram illustrates how natural language goals are preserved in the "Code Entity Space" through specific files that act as the agent's "journal."

**Diagram: Session Handoff and State Persistence**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Intent: 'Add Auth'"]
        B["Decision: 'Use Redis'"]
    end

    subgraph "Code_Entity_Space"
        P["PROGRESS.md"]
        D["DECISIONS.md"]
        G["Git_Commit_History"]
    end

    A -->|"Tracked in"| P
    B -->|"Recorded in"| D
    P -->|"Restores"| S2["New Session Context"]
    D -->|"Prevents Drift"| S2
    G -->|"Checkpoint"| S2
```
**Sources:** [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:36-50](), [docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:36-50]()

---

## The Verification Gap: Premature Victory

Modern neural networks are systematically overconfident [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md:12-13](). An agent often declares a task "complete" because the code *looks* reasonable, even if the runtime behavior is broken.

### Three-Layer Termination Check
To close the verification gap, the harness must enforce a multi-gate check before allowing the agent to "clock out" [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md:22-28]().

1.  **Layer 1: Static Analysis** (`lint`, `typecheck`).
2.  **Layer 2: Runtime Verification** (Unit tests, application startup).
3.  **Layer 3: System Confirmation** (End-to-end user flows).

### Bridging Natural Language to Code: Verification Logic
This diagram shows how the "Definition of Done" (Natural Language) is mapped to specific code execution entities.

**Diagram: The Multi-Gate Verification Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        DOD["Definition of Done"]
        DONE["Task Complete"]
    end

    subgraph "Code_Entity_Space"
        LC["npm run lint"]
        TC["npx tsc"]
        UT["npm test"]
        E2E["playwright test"]
    end

    DOD -->|"Implemented as"| LC
    DOD -->|"Implemented as"| TC
    LC & TC -->|"Gate 1"| UT
    UT -->|"Gate 2"| E2E
    E2E -->|"Gate 3"| DONE
```
**Sources:** [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md:22-35](), [docs/en/lectures/lecture-09-why-agents-declare-victory-too-early/index.md:81-100]()

---

## Overreach and Under-finish

**Overreach** occurs when an agent activates too many tasks simultaneously, diluting its reasoning budget ($C/k$) [docs/zh/lectures/lecture-07-why-agents-overreach-and-under-finish/index.md:14-16](). **Under-finish** is the resulting failure to bring any single task to a verified "passing" state [docs/zh/lectures/lecture-07-why-agents-overreach-and-under-finish/index.md:55-56]().

### WIP=1 Enforcement
The core solution is a **Work-In-Progress (WIP) Limit**. By forcing the agent to finish and verify one atomic task before starting the next, completion rates increase significantly (up to 37% in Anthropic's data) [docs/zh/lectures/lecture-07-why-agents-overreach-and-under-finish/index.md:29-31]().

**The Diagnostic Loop Implementation:**
The file `docs/en/lectures/lecture-01-why-capable-agents-still-fail/code/failure-pattern-demo.ts` simulates this 4-step failure pattern:
1.  **Incomplete Context**: [docs/en/lectures/lecture-01-why-capable-agents-still-fail/code/failure-pattern-demo.ts:58-72]()
2.  **Locally Reasonable Changes**: [docs/en/lectures/lecture-01-why-capable-agents-still-fail/code/failure-pattern-demo.ts:74-89]()
3.  **No Global Verification**: [docs/en/lectures/lecture-01-why-capable-agents-still-fail/code/failure-pattern-demo.ts:91-105]()
4.  **Premature Completion**: [docs/en/lectures/lecture-01-why-capable-agents-still-fail/code/failure-pattern-demo.ts:107-117]()

**Sources:** [docs/zh/lectures/lecture-07-why-agents-overreach-and-under-finish/index.md:14-41](), [docs/en/lectures/lecture-01-why-capable-agents-still-fail/code/failure-pattern-demo.ts:1-171]()

---

# Page: The Five-Subsystem Harness Architecture

# The Five-Subsystem Harness Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/lectures/lecture-02-what-a-harness-actually-is/code/harness-components.md](docs/en/lectures/lecture-02-what-a-harness-actually-is/code/harness-components.md)
- [docs/en/lectures/lecture-02-what-a-harness-actually-is/code/minimal-harness-loop.ts](docs/en/lectures/lecture-02-what-a-harness-actually-is/code/minimal-harness-loop.ts)
- [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md](docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md)
- [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md](docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md)
- [docs/en/lectures/lecture-04-why-one-giant-instruction-file-fails/code/AGENTS-short.md](docs/en/lectures/lecture-04-why-one-giant-instruction-file-fails/code/AGENTS-short.md)
- [docs/en/lectures/lecture-04-why-one-giant-instruction-file-fails/index.md](docs/en/lectures/lecture-04-why-one-giant-instruction-file-fails/index.md)
- [docs/en/lectures/lecture-06-why-initialization-needs-its-own-phase/code/init.sh](docs/en/lectures/lecture-06-why-initialization-needs-its-own-phase/code/init.sh)
- [docs/en/lectures/lecture-06-why-initialization-needs-its-own-phase/index.md](docs/en/lectures/lecture-06-why-initialization-needs-its-own-phase/index.md)
- [docs/en/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md](docs/en/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md)
- [docs/zh/lectures/lecture-02-what-a-harness-actually-is/index.md](docs/zh/lectures/lecture-02-what-a-harness-actually-is/index.md)
- [docs/zh/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md](docs/zh/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md)
- [docs/zh/lectures/lecture-04-why-one-giant-instruction-file-fails/index.md](docs/zh/lectures/lecture-04-why-one-giant-instruction-file-fails/index.md)
- [docs/zh/lectures/lecture-06-why-initialization-needs-its-own-phase/index.md](docs/zh/lectures/lecture-06-why-initialization-needs-its-own-phase/index.md)
- [docs/zh/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md](docs/zh/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md)

</details>



This page details the structural framework of a professional AI agent harness. Moving beyond simple "prompting," a robust harness is an engineering infrastructure composed of five distinct subsystems: **Instructions**, **State**, **Verification**, **Scope**, and **Session Lifecycle**. These subsystems work in concert to bridge the "Capability Gap"—the distance between what a model *can* do and what it *actually* achieves in a complex repository.

## Overview of the Five Subsystems

A harness is defined as everything in the engineering infrastructure outside the model weights [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:32-32](). The architecture follows a "Kitchen Analogy": just as a kitchen needs more than just ingredients (the model), it requires a stove, knives, and recipes to produce a meal [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:8-10]().

### The Subsystem Data Flow
The following diagram illustrates how information and control flow between the agent and the harness subsystems.

**Harness Subsystem Interaction Map**
```mermaid
flowchart LR
    subgraph "Instruction Subsystem"
        Rules["Project Rules<br/>(AGENTS.md / CLAUDE.md)"]
    end

    subgraph "State Subsystem"
        History["Session History<br/>(git commits / logs)"]
        Progress["Current Progress<br/>(PROGRESS.md)"]
    end

    subgraph "Scope Subsystem"
        Features["Feature List<br/>(feature_list.json)"]
    end

    subgraph "Verification Subsystem"
        Checks["Check Results<br/>(test / lint / build)"]
    end

    Agent["AI Agent<br/>(Model Weights)"]

    Rules --> Agent
    Progress --> Agent
    Features --> Agent
    Agent --> Tools["Tools<br/>(shell / files / git)"]
    Tools --> Env["Runtime Environment<br/>(deps / services)"]
    Env --> Checks
    Checks --> Agent
    Agent -- "Update State" --> Progress
```
**Sources:** [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:42-50](), [docs/en/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md:41-50]()

---

## 1. Instruction Subsystem (The Recipe Shelf)

The Instruction Subsystem manages how intent and constraints are communicated. The core principle is **"The Repo is the Spec"**: any information not in the repository effectively does not exist for the agent [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:16-18]().

### Key Components
*   **`AGENTS.md` / `CLAUDE.md`**: The entry point or "landing page" for the agent. It should be a "map, not a manual," typically under 100 lines [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:34-34]().
*   **Routing Architecture**: Instead of one giant file, instructions are split into topic-specific documents (e.g., `docs/api-patterns.md`) to avoid the "Lost in the Middle" effect, where LLMs ignore information buried in long texts [docs/en/lectures/lecture-04-why-one-giant-instruction-file-fails/index.md:20-22]().

| File | Role | Content Example |
| :--- | :--- | :--- |
| `AGENTS.md` | Router / Entry | Project overview, setup commands, links to docs [docs/en/lectures/lecture-04-why-one-giant-instruction-file-fails/index.md:64-84]() |
| `CONSTRAINTS.md` | Hard Rules | "All APIs must use OAuth 2.0" [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:85-86]() |
| `ARCHITECTURE.md` | Design Logic | Module responsibilities and interface boundaries [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:82-83]() |

**Sources:** [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:77-90](), [docs/en/lectures/lecture-04-why-one-giant-instruction-file-fails/index.md:33-35]()

---

## 2. State Subsystem (The Prep Station)

The State Subsystem ensures continuity across multiple agent sessions. Without structured state, agents suffer from "Context Anxiety"—re-reading the entire repo to figure out what happened previously.

### Implementation
*   **`PROGRESS.md`**: A file tracking what is done, what is in progress, and what is blocked [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:58-59]().
*   **ACID Principles for Agents**:
    *   **Atomicity**: Every logical change is wrapped in a git commit [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:96-96]().
    *   **Consistency**: The repo must pass all verification checks before a session ends [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:97-97]().
    *   **Durability**: Key decisions are persisted in files, not just conversation memory [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:99-99]().

**Sources:** [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:92-100]()

---

## 3. Verification Subsystem (The Quality Check)

This is the highest-ROI subsystem [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:60-60](). It provides the "Ground Truth" feedback loop that prevents agents from hallucinating success.

### Verification Commands
A harness must explicitly define how the agent can check its own work. These are typically mapped to a `Makefile` or shell scripts:
*   **Tests**: `pytest tests/ -x`
*   **Type Check**: `mypy src/ --strict`
*   **Lint**: `ruff check src/`
*   **Full Check**: `make check` (Aggregates all the above) [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:62-67]()

**Sources:** [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:60-69]()

---

## 4. Scope Subsystem (The Backbone)

The Scope Subsystem uses a **Feature List** as a harness primitive. It defines exactly what "done" means through a machine-readable state machine [docs/en/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md:10-12]().

### The Triple Structure
Each feature in the `feature_list.json` must contain three elements [docs/en/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md:55-55]():
1.  **Behavior Description**: What the feature does (e.g., "POST /cart returns 201").
2.  **Verification Command**: The exact command to run to prove it works.
3.  **State**: One of `not_started`, `active`, `blocked`, or `passing`.

**Feature State Transition Logic**
```mermaid
stateDiagram-v2
    [*] --> not_started
    not_started --> active : Scheduler picks task
    active --> active : Agent works / fails verification
    active --> passing : Verification command returns 0
    active --> blocked : External dependency missing
    passing --> [*]
```
**Sources:** [docs/en/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md:29-38](), [docs/en/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md:57-57]()

---

## 5. Session Lifecycle (The Workflow)

The lifecycle subsystem governs the "Initialization" phase. Professional harnesses separate **Initialization** from **Implementation** [docs/en/lectures/lecture-06-why-initialization-needs-its-own-phase/index.md:10-12]().

### The Initialization Phase
The goal of initialization is not to write feature code, but to establish a **Bootstrap Contract** [docs/en/lectures/lecture-06-why-initialization-needs-its-own-phase/index.md:55-55](). A project is "initialized" when a fresh agent session can:
1.  Run the environment (`make setup`).
2.  Pass at least one example test.
3.  See a clear task list (`PROGRESS.md`).
4.  Pick up the next step without human intervention [docs/en/lectures/lecture-06-why-initialization-needs-its-own-phase/index.md:63-71]().

**Lifecycle Flow: Natural Language to Code**
```mermaid
flowchart TD
    subgraph "Phase 1: Initialization"
        Init["init.sh / make setup"] --> Env["Environment Ready"]
        Env --> SmokeTest["Example Test Passing"]
        SmokeTest --> Contract["Generate AGENTS.md"]
    end

    subgraph "Phase 2: Implementation"
        Contract --> ReadFeatures["Read feature_list.json"]
        ReadFeatures --> RunTask["Execute Shell / Write Files"]
        RunTask --> Verify["Run make check"]
    end

    subgraph "Phase 3: Handoff"
        Verify --> UpdateProgress["Update PROGRESS.md"]
        UpdateProgress --> GitCommit["git commit -m '... '"]
    end
```
**Sources:** [docs/en/lectures/lecture-06-why-initialization-needs-its-own-phase/index.md:22-35](), [docs/en/lectures/lecture-06-why-initialization-needs-its-own-phase/code/init.sh](), [docs/en/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md:41-51]()

---

## Summary Table: Subsystem Responsibilities

| Subsystem | Primary Code Entity | Role |
| :--- | :--- | :--- |
| **Instructions** | `AGENTS.md`, `docs/*.md` | Define *how* to work and *what* the rules are. |
| **State** | `PROGRESS.md`, Git History | Define *where* we are in the timeline. |
| **Verification** | `Makefile`, `pytest`, `npm test` | Define *if* the work is correct. |
| **Scope** | `feature_list.json` | Define *what* exactly needs to be built. |
| **Lifecycle** | `init.sh`, `session-handoff.md` | Define *how* sessions start and end. |

**Sources:** [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:51-68](), [docs/en/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md:66-71]()

---

# Page: Verification, Testing, and Observability

# Verification, Testing, and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/lectures/lecture-09-why-agents-declare-victory-too-early/index.md](docs/en/lectures/lecture-09-why-agents-declare-victory-too-early/index.md)
- [docs/en/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md](docs/en/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md)
- [docs/en/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md](docs/en/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md)
- [docs/en/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md](docs/en/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md)
- [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md](docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md)
- [docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md](docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md)
- [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md](docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md)
- [docs/zh/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md](docs/zh/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md)

</details>



This page covers the critical subsystems responsible for determining when an agent has actually completed a task, ensuring system-wide correctness through end-to-end (E2E) testing, and maintaining long-term repository health through observability and clean-state management. These concepts bridge the gap between an agent "feeling" finished and the system being objectively verified.

## 1. The Verification-Validation Dual-Gate Model

Agents often suffer from **Confidence Calibration Bias**, where their self-reported confidence is significantly higher than their actual accuracy [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md:39-41](). To prevent "premature declaration of victory," the harness implements a three-layer termination check.

### Termination Check Flow
The harness replaces subjective agent judgment with objective, executable criteria.

| Layer | Focus | Implementation |
| :--- | :--- | :--- |
| **L1: Syntax & Static Analysis** | Basic correctness | Linting, Typechecking (`tsc`) |
| **L2: Runtime Behavior** | Functional units | Unit tests, Integration tests, Startup checks |
| **L3: System-Level Confirmation** | End-to-End flow | User scenario simulation, E2E test suites |

### The Dual-Gate Logic
1.  **Verification Gate**: "Did we build the thing right?" (Code matches specs, tests pass).
2.  **Validation Gate**: "Did we build the right thing?" (System behavior meets E2E requirements) [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md:42-42]().

**Termination Definition in CLAUDE.md:**
```markdown
## Definition of Done
- Functionality complete = E2E verification passed (not "code written")
- Mandatory verification hierarchy:
  1. Unit tests pass
  2. Integration tests pass
  3. E2E flow verification pass
- Layer N+1 cannot be started until Layer N passes.
```
[docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md:83-94]()

Sources: [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md:22-45](), [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md:81-101]()

---

## 2. E2E Testing Strategy

Unit tests are often blind to **Component Boundary Defects**—issues where individual parts work in isolation (often due to mocks) but fail during interaction [docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md:14-25]().

### Bridge: Natural Language Space to Code Entity Space (Testing)

The following diagram maps high-level testing concepts to the specific technical implementation requirements in the harness.

**System Verification Mapping**
```mermaid
graph TD
    subgraph "Natural Language Requirements"
        Req1["'Ensure file export works'"]
        Req2["'Don't break architecture rules'"]
    end

    subgraph "Code Entity Space (Harness)"
        E2E["E2E Test Suite"]
        Lint["Custom Lint Rules"]
        Msg["Agent-Facing Error Messages"]
        
        subgraph "Verification Targets"
            Renderer["src/renderer/"]
            Preload["src/preload/"]
            Main["src/main/"]
        end
    end

    Req1 --> E2E
    Req2 --> Lint
    E2E --> Renderer
    E2E --> Preload
    E2E --> Main
    Lint --> Msg
    Msg -.-> |"Instructional Feedback"| Agent["AI Agent"]
```
Sources: [docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md:36-50](), [docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md:105-113]()

### Instructional Error Messages
A key harness engineering principle is that error messages must contain **repair guidance**. Instead of a generic `Test failed`, the harness should provide actionable feedback:

*   **Bad**: `Error: Direct fs access in renderer`
*   **Good**: `ERROR: Found direct import of 'fs' in src/renderer/App.tsx:12. WHY: Renderer process has no access to Node.js APIs for security. FIX: Move file operations to src/preload/file-ops.ts and call via window.api.readFile().` [docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md:109-113]()

Sources: [docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md:62-68](), [docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md:105-113]()

---

## 3. Runtime and Process Observability

Observability in a harness is divided into two layers: **Runtime** (what the system did) and **Process** (why the agent made a decision) [docs/en/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:16-17]().

### The Observability Pipeline

**Observability Data Flow**
```mermaid
flowchart LR
    Contract["Sprint Contract<br/>(Scope & Criteria)"] --> Agent["Generator Agent"]
    Agent --> Runtime["Runtime Signals<br/>(Logs, Traces, Events)"]
    
    subgraph "Evaluation Engine"
        Runtime --> Eval["Evaluator Agent"]
        Contract --> Eval
        Rubric["Evaluator Rubric<br/>(Structured Scoring)"] --> Eval
    end
    
    Eval --> Verdict["Evidence-Based Feedback"]
    Verdict --> Agent
```
Sources: [docs/en/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:25-33](), [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:40-48]()

### Key Observability Artifacts
*   **Sprint Contract**: A negotiated agreement before coding starts that defines scope, verification standards, and exclusions [docs/en/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:83-104]().
*   **Evaluator Rubric**: A structured scoring table (Dimensions A-D) that removes subjective "vibes" from quality assessment [docs/en/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:105-117]().
*   **Task Trace**: A record of every decision path taken during a session, allowing for "black box" style debugging of agent failures [docs/en/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:18-18]().

Sources: [docs/en/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:14-21](), [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:54-61]()

---

## 4. Clean-State Session Management

Without active management, repositories developed by agents inevitably suffer from **Entropy Growth** [docs/en/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md:53-55](). Every session has a responsibility to leave the codebase in a "Clean State" for the next session.

### The Five Dimensions of Clean State
A session is only "done" if it satisfies all five criteria:

| Dimension | Requirement |
| :--- | :--- |
| **Build** | `npm run build` passes without errors. |
| **Test** | All tests (new and existing) pass in the CI environment. |
| **Progress** | `progress.md` or equivalent is updated with subtask status. |
| **Artifact** | Temporary debug files, logs, and `console.log` statements are removed. |
| **Startup** | The standard development path (`npm run dev`) is functional. |

Sources: [docs/en/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md:71-84](), [docs/zh/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md:62-70]()

### Bridge: Code Entities for Session Lifecycle

The following diagram maps the session management concepts to the specific scripts and files used in the repository.

**Session Handoff Architecture**
```mermaid
graph TD
    subgraph "Harness Control Files"
        CLAUDE["CLAUDE.md<br/>(Exit Checklist)"]
        PROGRESS["progress.md<br/>(Machine-readable state)"]
        QUAL["quality_doc.md<br/>(Module Ratings)"]
    end

    subgraph "Cleanup Operations"
        CleanScript["init.sh / cleanup scripts"]
        Idempotent["Idempotent Commands<br/>(rm -f, git checkout)"]
    end

    subgraph "Validation Scripts"
        Build["npm run build"]
        Test["npm test"]
        Dev["npm run dev"]
    end

    CLAUDE --> Build
    CLAUDE --> Test
    Build & Test --> PROGRESS
    PROGRESS --> QUAL
    CleanScript --> Idempotent
    Idempotent --> Dev
```
Sources: [docs/en/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md:93-104](), [docs/zh/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md:114-137](), [docs/zh/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md:150-160]()

### Impact of Clean State Discipline
Data from 12-week agent-led projects shows that projects **without** clean-state strategies see build pass rates drop to ~68% and session startup times exceed 60 minutes. Projects **with** these strategies maintain >95% pass rates and <10 minute startup times [docs/en/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md:57-69]().

Sources: [docs/en/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md:15-21](), [docs/zh/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md:77-90]()

---

# Page: Hands-On Projects

# Hands-On Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/en/projects/index.md](docs/en/projects/index.md)
- [docs/zh/projects/index.md](docs/zh/projects/index.md)

</details>



The "Hands-On Projects" section of the Learn Harness Engineering curriculum provides a practical, evolutionary path for building a robust environment around AI coding agents. While LLMs provide the reasoning "intelligence," the **Harness** provides the reliability, state management, and verification necessary for production-grade engineering tasks.

The projects are centered around an **Electron-based Personal Knowledge Base** application. Over six stages, you will evolve this application and its surrounding harness from a fragile, prompt-only setup into a highly observable, self-verifying system.

## Project Evolution Strategy

The curriculum uses a **Starter/Solution** pattern. Each project exists in two states:
- `starter/`: A workspace with specific "harness gaps" for you to fix.
- `solution/`: A reference implementation showing the completed harness and application features.

Projects are cumulative; the `starter` for Project $N+1$ is typically derived from the `solution` of Project $N$. This chain demonstrates how a harness grows in complexity alongside the application it governs [CLAUDE.md:49-49]().

### The Cumulative Chain

| Project | Focus | Primary Goal |
| :--- | :--- | :--- |
| **01** | Baseline vs. Minimal | Prove that rules (Harness) outperform raw prompts. |
| **02** | Agent-Readable Workspace | Structure the repo so the agent can "self-onboard." |
| **03** | Multi-Session Continuity | Ensure the agent can resume work after a context reset. |
| **04** | Incremental Indexing | Introduce runtime feedback and automated tool execution. |
| **05** | Grounded QA Verification | Use multi-agent evaluation to prevent "hallucinated victory." |
| **06** | Runtime Observability | Build the "Capstone" with full logging and clean-state resets. |

**Sources:** [README.md:60-77](), [docs/en/projects/index.md:9-14](), [CLAUDE.md:49-49]()

---

## 3.1 Projects 01–03: Building the Foundation

The first three projects focus on the transition from **Natural Language Prompts** to **File-Based State**. You will move away from copy-pasting instructions into a chat UI and toward a system where the agent reads its "brain" from the disk.

*   **Project 01**: Establishes the baseline. You compare a "Prompt-Only" agent against one guided by a `CLAUDE.md` file.
*   **Project 02**: Introduces the `AGENTS.md` entry point and structured `docs/` for progressive disclosure.
*   **Project 03**: Solves the "Context Anxiety" problem by implementing `progress.md` and `session-handoff.md` to track state across restarts.

For details, see [Projects 01–03: Building the Foundation](#3.1).

**Sources:** [docs/en/projects/index.md:9-11](), [README.md:119-120]()

---

## 3.2 Projects 04–06: Advanced Harness Features

The latter half of the course shifts focus from static organization to **Dynamic Verification**. Here, the harness acts as a "governor" that prevents the agent from committing code that hasn't been verified.

*   **Project 04**: Implements `init.sh` and automated test loops to provide immediate runtime feedback.
*   **Project 05**: Introduces an "Evaluator" role. You will build a verification gate that uses a second agent to check the first agent's work against a rubric.
*   **Project 06**: The Capstone. Integrates structured logging, `clean-state-checklist.md`, and a full E2E pipeline where the agent only stops when verification passes.

For details, see [Projects 04–06: Advanced Harness Features](#3.2).

**Sources:** [docs/en/projects/index.md:12-14](), [README.md:121-124]()

---

## 3.3 Shared Application Foundation

All projects are built on a shared technical stack to ensure consistency. This foundation is a multi-process Electron application written in TypeScript and React.

### System Architecture to Code Mapping

The following diagram maps the conceptual application layers to the specific directory structure and code entities found in `projects/shared/` and individual project folders.

**Application Entity Map**
```mermaid
graph TD
    subgraph "Renderer Process (UI)"
        A["React Components"] --> B["useContext(AppContext)"]
        B --> C["window.electronAPI"]
    end

    subgraph "Preload Script"
        C -- "Exposes" --> D["contextBridge.exposeInMainWorld"]
        D -- "Uses" --> E["ipcRenderer.invoke()"]
    end

    subgraph "Main Process (Node.js)"
        E -- "IPC_CHANNELS" --> F["ipcMain.handle()"]
        F --> G["Service Layer"]
        
        subgraph "Services"
            G --> H["DocumentService"]
            G --> I["IndexingService"]
            G --> J["QaService"]
            G --> K["PersistenceService"]
        end
    end

    subgraph "Data Layer (Disk)"
        H & K --> L["JSON/Text Files"]
    end
```

### Core Code Entities

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `IPC_CHANNELS` | Single source of truth for cross-process communication. | [src/shared/types.ts:1-50]() |
| `DocumentService` | Manages the CRUD operations for knowledge base entries. | [src/services/DocumentService.ts:1-100]() |
| `contextBridge` | The security boundary between the UI and Node.js. | [src/preload/index.ts:1-30]() |
| `main.ts` | Entry point for window management and service init. | [src/main/main.ts:1-60]() |

For details on the underlying application architecture, see [Shared Application Foundation](#3.3).

**Sources:** [CLAUDE.md:42-48](), [CLAUDE.md:53-55]()

---

# Page: Projects 01–03: Building the Foundation

# Projects 01–03: Building the Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/code/session-handoff.md](docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/code/session-handoff.md)
- [docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/code/session-simulator.ts](docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/code/session-simulator.ts)
- [docs/en/projects/project-01-baseline-vs-minimal-harness/index.md](docs/en/projects/project-01-baseline-vs-minimal-harness/index.md)
- [docs/en/projects/project-02-agent-readable-workspace/index.md](docs/en/projects/project-02-agent-readable-workspace/index.md)
- [docs/en/projects/project-03-multi-session-continuity/index.md](docs/en/projects/project-03-multi-session-continuity/index.md)

</details>



This section covers the first three projects in the curriculum, which establish the core infrastructure for an Electron-based personal knowledge base application. These projects demonstrate the transition from "prompt-only" agent interactions to a structured, "rules-first" harness engineering approach, focusing on repository readability and multi-session continuity.

## Project 01: Baseline vs. Minimal Harness

Project 01 establishes the baseline for measuring agent performance. The goal is to build a minimal Electron shell featuring a document list, a Q&A panel, and local data persistence [docs/en/projects/project-01-baseline-vs-minimal-harness/index.md:10-10]().

### Implementation Comparison
The project uses a "run-twice" methodology to compare two distinct interaction styles:
1.  **Baseline (Prompt-Only):** The agent is given a task with no supporting infrastructure or rules [docs/en/projects/project-01-baseline-vs-minimal-harness/index.md:12-12]().
2.  **Minimal Harness:** The agent starts with three critical files pre-placed in the repository: `AGENTS.md`, `init.sh`, and `feature_list.json` [docs/en/projects/project-01-baseline-vs-minimal-harness/index.md:25-25]().

### Data Flow: Initializing the Workspace
The `init.sh` script acts as the entry point, ensuring the environment is ready before the agent begins work. The `feature_list.json` acts as the source of truth for scope [docs/en/projects/project-01-baseline-vs-minimal-harness/index.md:12-12]().

**Sources:** [docs/en/projects/project-01-baseline-vs-minimal-harness/index.md:6-26]()

## Project 02: Agent-Readable Workspace

Project 02 focuses on "Readability" and the "System of Record" concept. It expands the application to include document importing, detailed views, and local persistence [docs/en/projects/project-02-agent-readable-workspace/index.md:10-10]().

### Architectural Documentation
This project introduces files designed to bridge the gap between the agent's mental model and the actual code:
*   **`ARCHITECTURE.md`**: Explains the structural layout and technical stack [docs/en/projects/project-02-agent-readable-workspace/index.md:12-12]().
*   **`PRODUCT.md`**: Defines the user requirements and functional boundaries [docs/en/projects/project-02-agent-readable-workspace/index.md:12-12]().
*   **`session-handoff.md`**: Captures the state of the project at the end of a session to prevent context loss [docs/en/projects/project-02-agent-readable-workspace/index.md:12-12]().

### Mapping Natural Language to Code Entities
The following diagram illustrates how the "Agent-Readable Workspace" maps high-level documentation to specific code structures within the Electron application.

**Diagram: Workspace Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["PRODUCT.md"]
        B["ARCHITECTURE.md"]
        C["session-handoff.md"]
    end

    subgraph "Code Entity Space"
        D["Main Process (main.ts)"]
        E["Renderer Process (App.tsx)"]
        F["IPC_CHANNELS"]
        G["PersistenceService.ts"]
    end

    A -- "Defines Requirements for" --> E
    B -- "Describes Flow of" --> F
    B -- "Defines Role of" --> D
    C -- "Tracks State in" --> G
```

**Sources:** [docs/en/projects/project-02-agent-readable-workspace/index.md:6-23]()

## Project 03: Multi-Session Continuity

Project 03 addresses the "Capability Gap" that occurs during long-running tasks. It introduces document chunking, metadata extraction, and citation-based Q&A [docs/en/projects/project-03-multi-session-continuity/index.md:10-10]().

### Verification Gates and Scope Control
The harness mechanism in Project 03 enforces strict verification. The agent is prohibited from marking a feature as "pass" in `feature_list.json` without providing verification evidence [docs/en/projects/project-03-multi-session-continuity/index.md:10-11]().

### The Session Handoff Mechanism
The `session-handoff.md` file is the primary tool for continuity. It categorizes work into:
1.  **Completed**: Verified tasks [docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/code/session-handoff.md:3-6]().
2.  **Broken or Unverified**: Tasks that were started but failed or lack evidence [docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/code/session-handoff.md:8-12]().
3.  **Next Best Step**: The immediate priority for the next session [docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/code/session-handoff.md:14-18]().

### Performance Impact of Handoffs
The `session-simulator.ts` utility demonstrates the efficiency gain of using handoff files. Without a handoff, a new session (Session B) must re-perform discovery steps (e.g., "Read project structure"), leading to duplicated work and wasted time [docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/code/session-simulator.ts:74-83]().

**Diagram: Session Continuity Logic**
```mermaid
sequenceDiagram
    participant SA as "Session A (Agent)"
    participant HO as "session-handoff.md"
    participant SB as "Session B (Agent)"
    
    SA->>SA: "runSession('Session A', 1, 3)"
    SA->>HO: "Write Completed/Broken/Next Steps"
    Note over HO: "Saves 190ms of discovery work"
    SB->>HO: "Read handoff"
    SB->>SB: "runSession('Session B', 4, 6)"
    Note right of SB: "No duplicatedSteps"
```

**Sources:** [docs/en/projects/project-03-multi-session-continuity/index.md:6-23](), [docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/code/session-handoff.md:1-18](), [docs/en/lectures/lecture-05-why-long-running-tasks-lose-continuity/code/session-simulator.ts:47-98]()

## Summary of Harness Evolution

| Project | Primary Focus | Key Harness Files |
| :--- | :--- | :--- |
| **01** | Baseline Comparison | `AGENTS.md`, `init.sh`, `feature_list.json` |
| **02** | Repository Readability | `ARCHITECTURE.md`, `PRODUCT.md`, `session-handoff.md` |
| **03** | Verification & Continuity | `feature_list.json` (strict), `session-handoff.md` (detailed) |

**Sources:** [docs/en/projects/project-01-baseline-vs-minimal-harness/index.md:25-25](), [docs/en/projects/project-02-agent-readable-workspace/index.md:12-12](), [docs/en/projects/project-03-multi-session-continuity/index.md:22-22]()

---

# Page: Projects 04–06: Advanced Harness Features

# Projects 04–06: Advanced Harness Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/projects/project-04-incremental-indexing/index.md](docs/en/projects/project-04-incremental-indexing/index.md)
- [docs/en/projects/project-05-grounded-qa-verification/index.md](docs/en/projects/project-05-grounded-qa-verification/index.md)
- [docs/en/projects/project-06-runtime-observability-and-debugging/index.md](docs/en/projects/project-06-runtime-observability-and-debugging/index.md)
- [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md](docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md)

</details>



This section covers the advanced evolution of the agent harness, moving from basic workspace organization to sophisticated runtime feedback, multi-agent verification, and full-lifecycle observability. These projects transform the harness from a static set of rules into a dynamic steering system that corrects agent behavior in real-time.

## Project 04: Incremental Indexing and Runtime Feedback

Project 04 focuses on bridging the gap between "code that looks correct" and "code that runs correctly" by introducing runtime observability and architectural constraints [docs/en/projects/project-04-incremental-indexing/index.md:10-12](). The primary mechanism is the implementation of incremental indexing—a feature that requires the agent to handle complex state transitions and error conditions [docs/en/projects/project-04-incremental-indexing/index.md:22-23]().

### Implementation Details
The harness is augmented with:
- **Startup and Import Logs**: Automated collection of system signals (application lifecycle, data flow, and error contexts) [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:75-81]().
- **Architecture Constraints**: Explicit rules to prevent cross-layer violations (e.g., ensuring the Renderer does not bypass the Preload layer to access Main process services).
- **Runtime Bug Injection**: A deliberate failure is planted in the indexing logic to test if the agent can diagnose the issue using the new log signals rather than blind guessing [docs/en/projects/project-04-incremental-indexing/index.md:10-12]().

### Data Flow: Runtime Signal Collection
The following diagram illustrates how the harness captures signals from the Electron application layers to provide feedback to the agent.

**Runtime Feedback Loop**
```mermaid
graph TD
    subgraph "Code Entity Space (Electron App)"
        Main["Main Process (Services)"]
        Preload["contextBridge (IPC)"]
        Renderer["React UI"]
        Logger["Structured Logger"]
    end

    subgraph "Natural Language Space (Harness)"
        Agent["Claude Code / Agent"]
        Logs[".harness/logs/runtime.log"]
        Rules["CLAUDE.md (Constraints)"]
    end

    Renderer -- "Triggers Indexing" --> Preload
    Preload -- "IPC_CHANNELS" --> Main
    Main -- "Writes Events" --> Logger
    Logger -- "Appends to" --> Logs
    Logs -- "Context for Debugging" --> Agent
    Rules -- "Restricts Path" --> Agent
    Agent -- "Fixes Bug in" --> Main
```
Sources: [docs/en/projects/project-04-incremental-indexing/index.md:10-23](), [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:40-52]()

---

## Project 05: Grounded QA Verification

Project 05 introduces **Role Separation** to solve the "Victory Gap"—where agents declare a task finished before it is actually functional [docs/en/projects/project-05-grounded-qa-verification/index.md:10-12](). It moves the harness toward a "Planner-Generator-Evaluator" architecture [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:28-34]().

### Key Components
- **The Generator**: Implements features (e.g., multi-turn conversation or citation panels) [docs/en/projects/project-05-grounded-qa-verification/index.md:12-13]().
- **The Evaluator**: Uses a structured rubric to review the Generator's work against evidence-based criteria [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:105-117]().
- **Sprint Contracts**: Negotiated agreements between roles that define the "Definition of Done" (DoD) before coding begins [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:85-103]().

### Multi-Agent Coordination
The evaluation process is "grounded," meaning the Evaluator must cite specific logs or UI states (via tools like Playwright) to justify a rejection [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:144-146]().

**Multi-Agent Verification Flow**
```mermaid
flowchart TD
    subgraph "Harness Roles"
        P["Planner (Scope)"]
        G["Generator (Implementation)"]
        E["Evaluator (Verification)"]
    end

    subgraph "Verification Artifacts"
        Contract["Sprint Contract"]
        Rubric["Evaluator Rubric"]
        Evidence["Runtime Evidence (Logs/UI)"]
    end

    P -- "Defines" --> Contract
    Contract -- "Guides" --> G
    G -- "Submits Work" --> E
    Rubric -- "Standardizes" --> E
    Evidence -- "Grounds" --> E
    E -- "Detailed Feedback" --> G
    E -- "Approval" --> Done["Clean State Handoff"]
```
Sources: [docs/en/projects/project-05-grounded-qa-verification/index.md:10-23](), [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:40-48](), [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:138-148]()

---

## Project 06: Runtime Observability and Debugging (Capstone)

Project 06 is the cumulative capstone where all previous subsystems are integrated into a single, high-performance environment [docs/en/projects/project-06-runtime-observability-and-debugging/index.md:10-12](). It introduces the concept of **Ablation Studies**, where components are removed one-by-one to measure their specific impact on agent success rates [docs/en/projects/project-06-runtime-observability-and-debugging/index.md:12-13]().

### Advanced Observability
The capstone implements **Double-Layer Observability** [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:36-61]():
1.  **Runtime Observability**: System signals (logs, traces, health checks) answering "What did the system do?"
2.  **Process Observability**: Harness artifacts (sprint contracts, rubrics) answering "Why was this decision made?"

### Clean State Management
A critical requirement of the capstone is the **Clean Handoff**. Every session must leave the repository in a state where a new agent session can resume without 30-50% of its time being wasted on "repeated diagnosis" [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:24-25]().

### Capstone Evaluation Rubric
The final harness is measured against a structured rubric:

| Dimension | A (Success) | D (Failure) |
| :--- | :--- | :--- |
| **Code Correctness** | All E2E tests pass [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:114]() | Compilation fails [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:114]() |
| **Architecture** | Zero cross-layer violations [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:115]() | Severe pattern violations [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:115]() |
| **Observability** | Full trace available for task [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:116]() | No logs/blind retries [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:116]() |

Sources: [docs/en/projects/project-06-runtime-observability-and-debugging/index.md:10-25](), [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:109-117]()

---

# Page: Shared Application Foundation

# Shared Application Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [CLAUDE.md](CLAUDE.md)
- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [docs/en/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md](docs/en/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md)

</details>



The Learn Harness Engineering curriculum is built upon a consistent, production-grade Electron application architecture. This foundation serves as the "System under Test" (SUT) and the "Environment" that AI agents must navigate, modify, and verify across all six projects. By using a shared four-layer architecture, the course allows students to focus on harness engineering patterns rather than reinventing application boilerplate.

## Four-Layer Architecture

The application is structured into four distinct layers to ensure a clean separation of concerns, type safety across process boundaries, and a modular service-oriented design.

### 1. Main Process (`src/main/`)
The entry point of the application. It manages the native window lifecycle, initializes the service layer, and sets up Inter-Process Communication (IPC) handlers.
*   **Key Responsibility:** Bootstrapping the application and granting the Renderer access to system resources via controlled IPC.
*   **File Citation:** [CLAUDE.md:43-43]()

### 2. Preload Script (`src/preload/`)
A bridge between the Node.js-enabled Main process and the web-based Renderer process. It uses Electron's `contextBridge` to expose a subset of the service layer API to the window object without exposing full Node.js capabilities.
*   **Key Responsibility:** Security and type-safe API exposure.
*   **File Citation:** [CLAUDE.md:44-44]()

### 3. Renderer Process (`src/renderer/`)
A React-based user interface. It consumes the API exposed by the Preload script to display documents, manage indexing status, and provide a Q&A interface.
*   **Key Responsibility:** UI rendering and user interaction.
*   **File Citation:** [CLAUDE.md:45-45]()

### 4. Service Layer (`src/services/`)
A collection of domain-specific classes that handle the actual business logic. These services are instantiated in the Main process and invoked via IPC.
*   **Key Responsibility:** Data persistence, document processing, and simulated AI logic.
*   **File Citation:** [CLAUDE.md:46-46]()

### System Entity Map: Process and Data Flow

The following diagram illustrates how the code entities across these four layers interact during a standard operation (e.g., fetching a document list).

```mermaid
graph TD
    subgraph "Renderer Process (React)"
        UI["DocumentList Component"]
        API["window.electronAPI"]
    end

    subgraph "Preload Layer"
        CB["contextBridge.exposeInMainWorld"]
    end

    subgraph "Main Process (Node.js)"
        IPC["ipcMain.handle"]
        DS["DocumentService"]
        IS["IndexingService"]
        QS["QaService"]
        PS["PersistenceService"]
    end

    UI -->|"calls"| API
    API -->|"invokes IPC_CHANNELS"| CB
    CB -->|"sends message"| IPC
    IPC -->|"calls method"| DS
    DS -->|"uses"| PS
    IS -->|"updates"| PS
    QS -->|"reads"| DS
```
**Sources:** [CLAUDE.md:42-47](), [CLAUDE.md:53-53]()

---

## Inter-Process Communication (IPC)

To maintain strict type safety and prevent "magic strings" in the codebase, all IPC communication is governed by a central constants file.

### IPC_CHANNELS
The `IPC_CHANNELS` constant in `src/shared/types.ts` serves as the single source of truth for all communication between the Renderer and Main processes. This ensures that if a service method name changes, the compiler catches the mismatch in both the IPC handler and the UI caller.

| Channel Constant | Purpose | Service Involved |
| :--- | :--- | :--- |
| `DOCUMENTS_GET_ALL` | Retrieves all local documents | `DocumentService` |
| `INDEXING_START` | Triggers the background indexing process | `IndexingService` |
| `QA_QUERY` | Sends a question to the mock QA engine | `QaService` |
| `PERSISTENCE_SAVE` | Saves application state/settings | `PersistenceService` |

**Sources:** [CLAUDE.md:47-47](), [CLAUDE.md:53-53]()

---

## The Service Layer

The core functionality of the knowledge base is encapsulated in four primary services. These services do not use a traditional database; instead, they operate directly on the local filesystem using JSON and text files to remain "Agent-Readable."

### DocumentService
Manages the lifecycle of documents within the workspace.
*   **Functions:** Loading file contents, listing directories, and providing document metadata.
*   **Implementation Note:** It provides the raw data that the `IndexingService` consumes.

### IndexingService
Simulates the process of creating a searchable index from the documents.
*   **Functions:** Tracking indexing progress, managing "last-indexed" timestamps, and handling incremental updates.
*   **Harness Integration:** In Project 04, this service is expanded to handle incremental indexing logic, which agents must verify.

### QaService
Provides the interface for querying the document collection.
*   **Functions:** Taking a natural language string and returning a structured answer.
*   **Implementation Note:** Returns mock answers with citations to demonstrate how an agent should handle grounded verification.

### PersistenceService
A low-level utility used by other services to commit data to disk.
*   **Functions:** Reading/writing JSON configuration files.
*   **Data Storage:** All data is stored locally as JSON/text files.

**Sources:** [CLAUDE.md:46-46](), [CLAUDE.md:54-55]()

---

## Cross-Boundary Type Safety

The application uses a shared types file to bridge the gap between the Node.js Main process and the Browser-based Renderer.

### Code Entity Mapping: `src/shared/types.ts`

This file is the "glue" that allows the AI agent to understand the contract between different subsystems.

```mermaid
classDiagram
    class IPC_CHANNELS {
        <<enumeration>>
        DOCUMENTS_GET_ALL
        INDEXING_START
        QA_QUERY
    }

    class Document {
        +string id
        +string title
        +string content
        +string path
    }

    class QaResponse {
        +string answer
        +string[] citations
        +float confidence
    }

    class ElectronAPI {
        +getDocuments() Promise~Document[]~
        +startIndexing() Promise~void~
        +askQuestion(q) Promise~QaResponse~
    }

    ElectronAPI ..> Document : returns
    ElectronAPI ..> QaResponse : returns
    ElectronAPI ..> IPC_CHANNELS : uses
```
**Sources:** [CLAUDE.md:47-47](), [CLAUDE.md:53-53]()

---

## Development and Build Tooling

The foundation includes a standardized set of scripts to ensure the environment is consistent for both human developers and AI agents.

### Key Scripts
*   **`npm run dev`**: Uses a custom `scripts/dev.js` to build the TypeScript source and launch the Electron application simultaneously. [CLAUDE.md:24-24]()
*   **`npm run check`**: Runs type-checking against two separate configurations: `tsconfig.json` (for the React Renderer) and `tsconfig.node.json` (for the Main and Preload processes). [CLAUDE.md:25-25](), [CLAUDE.md:58-58]()
*   **`npm run test`**: Executes the Vitest suite. This is the primary verification gate used in the `init.sh` and `AGENTS.md` harness files. [CLAUDE.md:26-27]()

### Multi-Config TypeScript
Because Electron involves two different environments (Node.js and Chromium), the foundation uses a dual-tsconfig approach:
1.  **Renderer:** Targets web APIs and React JSX.
2.  **Node (Main/Preload):** Targets Node.js APIs and Electron-specific globals.

**Sources:** [CLAUDE.md:21-28](), [CLAUDE.md:58-58]()

---

# Page: Harness Creator Skill

# Harness Creator Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/skills/index.md](docs/en/skills/index.md)
- [docs/zh/skills/index.md](docs/zh/skills/index.md)
- [skills/README-CN.md](skills/README-CN.md)
- [skills/README.md](skills/README.md)
- [skills/harness-creator/README.md](skills/harness-creator/README.md)
- [skills/harness-creator/SKILL.md](skills/harness-creator/SKILL.md)
- [skills/harness-creator/SKILL.md.en](skills/harness-creator/SKILL.md.en)
- [skills/harness-creator/metadata.json](skills/harness-creator/metadata.json)

</details>



The `harness-creator` skill is a production-grade, reusable package designed for AI coding agents (such as Claude Code, Cursor, and Windsurf) to help them scaffold, assess, and improve their own operating environments [docs/en/skills/index.md:5-7](). It encapsulates the methodology taught in this course into a self-contained prompt template and resource library that agents can load to perform specialized harness engineering tasks [docs/en/skills/index.md:3-4]().

### Purpose and Scope

The primary goal of the `harness-creator` skill is to bridge the gap between a "naked" agent and a reliable, production-ready autonomous worker. It provides the agent with the mental models and file templates necessary to manage its own context, state, and verification [skills/harness-creator/README.md:13-20]().

**Key Capabilities:**
*   **Scaffolding:** Generating `AGENTS.md`, feature lists, and verification workflows from scratch [skills/harness-creator/README.md:16]().
*   **Assessment:** Scoring existing harnesses against the five-subsystem framework to identify bottlenecks [skills/harness-creator/SKILL.md:98-109]().
*   **Continuity Design:** Implementing memory persistence and session handoff procedures to prevent "agent amnesia" [skills/harness-creator/README.md:18]().
*   **Benchmarking:** Quantifying the improvement in agent reliability after applying harness patterns [skills/harness-creator/SKILL.md:149-158]().

### Skill Architecture

The skill follows a standardized structure that allows for progressive disclosure, ensuring the agent is not overwhelmed with information until it is needed [skills/README.md:43-51]().

**Skill Component Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Improve agent reliability'"]
        B["'Create AGENTS.md'"]
        C["'Agent forgets context'"]
    end

    subgraph "Code Entity Space (harness-creator skill)"
        D["metadata.json (Triggers)"]
        E["SKILL.md (Entry Point)"]
        F["templates/ (Scaffolds)"]
        G["references/ (Knowledge Base)"]
        H["evals/ (Test Cases)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
```
Sources: [skills/harness-creator/metadata.json:19-43](), [skills/README.md:43-51]()

### The Five-Subsystem Framework

The `harness-creator` skill organizes all interventions around five core subsystems. When an agent assesses a project, it scores each of these from 1 to 5 to determine where the harness is failing [skills/harness-creator/SKILL.md:70-80]().

| Subsystem | Code Entities / Artifacts | Role |
| :--- | :--- | :--- |
| **Instructions** | `AGENTS.md`, `CLAUDE.md`, `docs/` | The "Recipe Shelf": Routing layer and progressive disclosure [skills/harness-creator/SKILL.md:74](). |
| **State** | `feature_list.json`, `progress.md` | The "Prep Station": Tracking what is done and what remains [skills/harness-creator/SKILL.md:75](). |
| **Verification** | `npm test`, `init.sh`, Type checks | The "Quality Check": Explicit commands the agent MUST run [skills/harness-creator/SKILL.md:76](). |
| **Scope** | `AGENTS.md` (Working Rules) | "Task Boundaries": One-feature-at-a-time policies [skills/harness-creator/SKILL.md:77](). |
| **Lifecycle** | `init.sh`, `session-handoff.md` | "Session Management": Clean-state and handoff procedures [skills/harness-creator/SKILL.md:78](). |

**Harness Evaluation Workflow**

```mermaid
graph LR
    node_start["User Request"] --> node_assess["SKILL.md: Phase 2 Assessment"]
    node_assess --> node_score["Score Subsystems (1-5)"]
    node_score --> node_bottleneck["Identify Bottleneck"]
    node_bottleneck --> node_design["SKILL.md: Phase 3 Design"]
    node_design --> node_impl["Generate Templates"]
    
    subgraph "Subsystem Entities"
        direction TB
        E1["Instructions: AGENTS.md"]
        E2["State: feature_list.json"]
        E3["Verification: init.sh"]
    end
    
    node_impl -.-> E1
    node_impl -.-> E2
    node_impl -.-> E3
```
Sources: [skills/harness-creator/SKILL.md:98-140](), [skills/harness-creator/README.md:22-30]()

### Reference Patterns and Templates

To support its engineering tasks, the skill bundles deep-dive documentation and copy-ready files. These are used by the agent to implement specific fixes (e.g., adding a Tool Registry if the agent is performing dangerous actions).

*   **Harness Patterns Reference:** Six technical guides covering advanced topics like JIT context loading, tool safety pipelines, and multi-agent researcher/implementer workflows. For details, see [Harness Patterns Reference](#4.1).
*   **Harness Templates:** Standardized file structures for `AGENTS.md`, `feature-list.json`, and `progress.md` that ensure consistency across different projects. For details, see [Harness Templates](#4.2).

### Development Methodology

The `harness-creator` was built using Anthropic's **skill-creator** methodology [docs/en/skills/index.md:44-46](). It includes a suite of five built-in evaluation test cases located in `evals/evals.json` to verify that the skill correctly scaffolds harnesses and identifies session continuity gaps [skills/harness-creator/README.md:112-121]().

Sources: [docs/en/skills/index.md:44-46](), [skills/harness-creator/README.md:112-121](), [skills/harness-creator/metadata.json:1-55]()

---

# Page: Harness Patterns Reference

# Harness Patterns Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness-creator/references/context-engineering-pattern.md](skills/harness-creator/references/context-engineering-pattern.md)
- [skills/harness-creator/references/gotchas.md](skills/harness-creator/references/gotchas.md)
- [skills/harness-creator/references/lifecycle-bootstrap-pattern.md](skills/harness-creator/references/lifecycle-bootstrap-pattern.md)
- [skills/harness-creator/references/memory-persistence-pattern.md](skills/harness-creator/references/memory-persistence-pattern.md)
- [skills/harness-creator/references/multi-agent-pattern.md](skills/harness-creator/references/multi-agent-pattern.md)
- [skills/harness-creator/references/tool-registry-pattern.md](skills/harness-creator/references/tool-registry-pattern.md)

</details>



This page provides a detailed technical reference for the six core harness engineering patterns used to build robust, scalable, and safe AI agent runtimes. These patterns address the fundamental "Capability Gap" by providing structured interfaces for context, memory, lifecycle, and tool execution.

## 1. Context Engineering Pattern

Context is a finite budget that must be managed through explicit operations rather than a raw data dump. Poor context management leads to "Context Anxiety," where agents lose track of architectural constraints or become overwhelmed by low-level details.

### Implementation Logic
The pattern relies on **Progressive Disclosure**, loading information only when the agent's current state or task requires it.

| Operation | Description | Code Entity / Strategy |
|:---|:---|:---|
| **SELECT** | Just-in-time loading of specific files or documentation. | `Tier 3: Resources` (Loaded on demand) |
| **WRITE** | Persisting agent discoveries back to storage. | `Auto-memory` / `Progress logs` |
| **COMPRESS** | Summarizing older turns when the window hits a threshold (e.g., 80%). | `Reactive compaction` |
| **ISOLATE** | Preventing delegated worker context from polluting the parent. | `Coordinator Pattern` |

### Context Budgeting and Flow
The following diagram bridges the natural language requirement of "managing a budget" to the code-level enforcement of tiers and caps.

**Diagram: Context Tiering and Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Goal"] --> B["Task Context"]
    end

    subgraph "Code Entity Space"
        B --> C["Tier 1: Metadata"]
        C --> D["feature_list.json"]
        C --> E["session_status"]

        B --> F["Tier 2: Instructions"]
        F --> G["AGENTS.md"]
        F --> H["CLAUDE.md"]

        B --> I["Tier 3: Resources"]
        I --> J["read_file() call"]
        I --> K["grep_search() call"]
    end

    subgraph "Enforcement"
        L["Hard Caps (25KB/200 lines)"] -.-> D
        M["Memoization + Manual Invalidation"] -.-> I
        N["Compaction Trigger (80%)"] -.-> B
    end
```

**Sources:** [skills/harness-creator/references/context-engineering-pattern.md:14-40](), [skills/harness-creator/references/context-engineering-pattern.md:60-89](), [skills/harness-creator/references/context-engineering-pattern.md:128-142]()

---

## 2. Memory and Persistence Pattern

Persistent memory allows an agent to accumulate "working knowledge" across sessions, preventing the need for users to repeat corrections (e.g., "use bun, not npm").

### The Two-Step Save Invariant
To prevent index corruption during crashes, every memory write follows a strict sequence:
1. **Topic Write**: Write the full detail to a dedicated file in `.claude/memory/topics/`.
2. **Index Append**: Append a one-line "hook" pointer to the main index.

### Priority Hierarchy
When instructions conflict, the harness follows a "Local Wins" resolution:
`Organization Policy` → `User Settings` → `Project Rules` → `Local Overrides (.local.md)`.

**Sources:** [skills/harness-creator/references/memory-persistence-pattern.md:15-31](), [skills/harness-creator/references/memory-persistence-pattern.md:54-62]()

---

## 3. Lifecycle and Bootstrap Pattern

The Bootstrap pattern ensures that security-sensitive subsystems (like telemetry or secret environment variables) do not activate until a "Trust Boundary" is explicitly crossed by the user.

### Dependency-Ordered Stages
The `AgentBootstrap` class manages initialization through memoized stages to ensure the runtime is stable before tools are exposed.

| Stage | Name | Description |
|:---|:---|:---|
| **1** | `minimal-context` | Identifies `cwd` and `entryMode` (CLI/SDK). |
| **2** | `load-tools` | Loads read-only tools that are safe before trust is granted. |
| **3** | `trust-boundary` | User grants consent to the workspace. |
| **4** | `load-sensitive` | Loads `telemetry` and `secretEnvVars`. |

**Sources:** [skills/harness-creator/references/lifecycle-bootstrap-pattern.md:57-71](), [skills/harness-creator/references/lifecycle-bootstrap-pattern.md:142-180]()

---

## 4. Multi-Agent Coordination Pattern

Multi-agent patterns solve context limits by splitting work between specialized roles. The critical rule is that the **Coordinator must synthesize, not just delegate.**

### Delegation Models
1. **Coordinator**: Workers start with zero context inheritance. Safest for complex research-to-implementation flows.
2. **Fork**: Child inherits full parent history. **Must be single-level only** to prevent exponential context cost.
3. **Swarm**: Peer-to-peer coordination via a shared task list.

**Diagram: Multi-Agent Work Unit Lifecycle**
```mermaid
sequenceDiagram
    participant C as [Coordinator]
    participant R as [TaskRegistry]
    participant W as [Worker (Researcher)]

    C->>R: registerWork(type: 'research')
    R-->>C: return taskId (e.g., 'research-001')
    C->>W: spawn(prompt, toolFilter: ['read'])
    Note over W: Worker executes independently
    W->>R: updateState(taskId, 'completed', output)
    R-->>C: notifyParent(taskId)
    C->>R: evictTask(taskId)
    Note over R: Phase 1: Clean Disk Output<br/>Phase 2: Clean In-Memory Record
```

**Sources:** [skills/harness-creator/references/multi-agent-pattern.md:17-47](), [skills/harness-creator/references/multi-agent-pattern.md:101-118](), [skills/harness-creator/references/lifecycle-bootstrap-pattern.md:47-56]()

---

## 5. Tool Registry and Safety Pattern

The `ToolRegistry` implements a **fail-closed** architecture. Tools are assumed to be unsafe and non-concurrent unless explicitly classified otherwise.

### Concurrency Classification
Concurrency is determined **per-call**, not per-tool. For example, a `shell` tool is concurrent-safe when running `ls`, but unsafe when running `rm -rf`.

```typescript
// Runtime classification logic
function isCallConcurrentSafe(call: ToolCall): boolean {
  if (call.args.command.startsWith('rm -rf')) return false; // Serialize
  if (call.args.command.startsWith('cat')) return true;    // Parallelize
  return false; // Default fail-closed
}
```

**Sources:** [skills/harness-creator/references/tool-registry-pattern.md:15-38](), [skills/harness-creator/references/gotchas.md:65-77]()

---

## 6. Common Gotchas

A summary of non-obvious failure modes identified during harness development.

| Gotcha | Symptom | Root Cause | Fix |
|:---|:---|:---|:---|
| **Silent Truncation** | Memories "disappear." | Index hits 25KB/200-line cap at read-time. | Use one-line hooks in index; keep details in topic files. |
| **Race Windows** | Agent misses recent turn data. | User starts Turn N+1 before background extraction for Turn N finishes. | Coalesce concurrent extraction requests; advance cursor only after success. |
| **Context Explosion** | Token costs skyrocket. | Recursive forks (Child spawning Grandchild). | Enforce single-level invariant in `spawn()` logic. |
| **Stale Context** | Model sees old file data. | `ContextBuilder` is memoized but mutation didn't trigger invalidation. | Call `context.cache.invalidate(key)` at every mutation point. |

**Sources:** [skills/harness-creator/references/gotchas.md:8-18](), [skills/harness-creator/references/gotchas.md:39-47](), [skills/harness-creator/references/gotchas.md:101-108](), [skills/harness-creator/references/gotchas.md:111-126]()

---

# Page: Harness Templates

# Harness Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness-creator/evals/evals.json](skills/harness-creator/evals/evals.json)
- [skills/harness-creator/templates/agents.md](skills/harness-creator/templates/agents.md)
- [skills/harness-creator/templates/feature-list.json](skills/harness-creator/templates/feature-list.json)
- [skills/harness-creator/templates/feature-list.schema.json](skills/harness-creator/templates/feature-list.schema.json)
- [skills/harness-creator/templates/init.sh](skills/harness-creator/templates/init.sh)
- [skills/harness-creator/templates/progress.md](skills/harness-creator/templates/progress.md)

</details>



The `harness-creator` skill bundles a set of copy-ready template files designed to scaffold a high-reliability development environment for AI agents. These templates implement the five-subsystem harness architecture by providing standardized structures for instructions, state tracking, and verification workflows.

## Template Overview

The templates serve as the "System of Record" for the agent, bridging the gap between natural language requirements and executable code state.

| File | Subsystem | Role |
| :--- | :--- | :--- |
| `AGENTS.md` | **Instructions** | Primary entry point and behavioral constraints for the agent. |
| `feature-list.json` | **Scope / State** | Machine-readable source of truth for project progress. |
| `init.sh` | **Verification** | Executable baseline to ensure the environment is healthy. |
| `progress.md` | **Session Lifecycle** | Human-readable log for multi-session continuity and handoffs. |

**Sources:** [skills/harness-creator/evals/evals.json:1-17](), [skills/harness-creator/templates/agents.md:1-32]()

---

## AGENTS.md: The Instruction Layer

`AGENTS.md` is the first file an agent is instructed to read. It defines the "Rules of Engagement" and the mandatory startup workflow.

### Startup Workflow Implementation
The template enforces a 6-step verification process before the agent is permitted to write code:
1. **Environment Check**: `pwd` to confirm context.
2. **Instruction Consumption**: Read `AGENTS.md` and `ARCHITECTURE.md`.
3. **Health Check**: Execute `./init.sh`.
4. **Scope Discovery**: Read `feature_list.json`.
5. **Context Sync**: Review recent git commits.

### Data Flow: Instruction to Action
The following diagram illustrates how `AGENTS.md` governs the agent's transition from "Idle" to "Working" state.

**Agent Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt"] --> B["AGENTS.md Instructions"]
        B --> C["Working Rules: 'One feature at a time'"]
    end

    subgraph "Code Entity Space"
        C --> D["./init.sh (Verification)"]
        D --> E["feature-list.json (Scope)"]
        E --> F["progress.md (State)"]
        F --> G["Feature Implementation"]
    end

    G --> H["Definition of Done"]
    H --> I["Update feature-list.json"]
    I --> J["Update progress.md"]
```
**Sources:** [skills/harness-creator/templates/agents.md:5-25](), [skills/harness-creator/templates/agents.md:33-41]()

---

## feature-list.json: The Scope Layer

This template provides a structured, machine-readable manifest of all features. It prevents "Scope Creep" and "Context Anxiety" by explicitly defining dependencies and completion evidence.

### Schema Enforcement
The file `feature-list.schema.json` defines the strict structure required for the agent to parse the state correctly:
- `id`: Unique identifier using the pattern `^feat-\d+$` [skills/harness-creator/templates/feature-list.schema.json:12-16]().
- `status`: Enum of `not-started`, `in-progress`, `blocked`, or `done` [skills/harness-creator/templates/feature-list.schema.json:32-36]().
- `dependencies`: Array of IDs that must be completed first [skills/harness-creator/templates/feature-list.schema.json:25-31]().

### Feature Lifecycle Mapping
```mermaid
graph LR
    subgraph "Feature State Machine"
        NS["'not-started'"] -- "Agent selects feat-XXX" --> IP["'in-progress'"]
        IP -- "Blocker encountered" --> BL["'blocked'"]
        IP -- "Verification passes" --> D["'done'"]
    end

    subgraph "Verification Artifacts"
        D --> E["'evidence' field in JSON"]
        D --> F["'Evidence of Completion' in progress.md"]
    end
```
**Sources:** [skills/harness-creator/templates/feature-list.json:1-44](), [skills/harness-creator/templates/feature-list.schema.json:1-47]()

---

## init.sh: The Verification Layer

The `init.sh` script is the "Ground Truth" for environment health. It collapses complex verification steps into a single, idempotent command that the agent can run frequently.

### Implementation Details
The script utilizes `set -e` to ensure immediate failure if any step in the pipeline fails [skills/harness-creator/templates/init.sh:2-2](). It typically executes:
1. Dependency installation (`npm install`) [skills/harness-creator/templates/init.sh:6-6]().
2. Static analysis (`npm run check`) [skills/harness-creator/templates/init.sh:7-7]().
3. Unit/Integration testing (`npm test`) [skills/harness-creator/templates/init.sh:8-8]().
4. Build verification (`npm run build`) [skills/harness-creator/templates/init.sh:9-9]().

**Sources:** [skills/harness-creator/templates/init.sh:1-18](), [skills/harness-creator/templates/agents.md:52-60]()

---

## progress.md: The Session Lifecycle Layer

`progress.md` manages "Session Continuity." It captures the transient state that is often lost when an LLM context window is reset.

### Key Sections
- **Current State**: Tracks the `Active Feature` and `Last Updated` timestamp [skills/harness-creator/templates/progress.md:3-8]().
- **Decisions Made**: Records the "Why" behind code changes to prevent the agent from reverting intentional architectural choices in future sessions [skills/harness-creator/templates/progress.md:32-37]().
- **Evidence of Completion**: Forces the agent to paste actual command output (e.g., test results) to prove a feature is finished [skills/harness-creator/templates/progress.md:43-48]().

### Multi-Session Data Flow
```mermaid
sequenceDiagram
    participant S1 as Session N
    participant FS as File System (System of Record)
    participant S2 as Session N+1

    Note over S1: Implements feat-001
    S1->>FS: Update progress.md (What's Done / Next)
    S1->>FS: Update feature-list.json (Status: done)
    S1->>FS: git commit
    
    Note over S2: Reads AGENTS.md
    S2->>FS: Read progress.md (Context Sync)
    S2->>FS: Read feature-list.json (Next Scope)
    Note over S2: Resumes exactly where S1 left off
```
**Sources:** [skills/harness-creator/templates/progress.md:1-52](), [skills/harness-creator/evals/evals.json:19-30]()

---

# Page: Resource Library

# Resource Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/en/projects/index.md](docs/en/projects/index.md)
- [docs/zh/projects/index.md](docs/zh/projects/index.md)

</details>



The **Resource Library** serves as a centralized repository of copy-ready templates, reference guides, and advanced standard operating procedures (SOPs) designed to bridge the gap between raw LLM capabilities and reliable engineering output. These resources are located in the `docs/en/resources` and `docs/zh/resources` directories and are categorized into minimal starting points, comprehensive reference flows, and high-maturity enterprise packs.

The library is designed to support the **Harness Pattern**, where the environment governs the agent's execution through five key subsystems: Instructions, State, Verification, Scope, and Session Lifecycle [README.md:60-77]().

## Resource Hierarchy and Mapping

The library transitions from simple markdown-based guidance to complex, multi-layered architectural standards. The following diagram illustrates how these resources map to the internal system entities used by coding agents like `claude-code`.

### From Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space (Resources)"
        A["Minimal Templates"] -- "Defines" --> B["AGENTS.md / CLAUDE.md"]
        C["Reference Guides"] -- "Standardizes" --> D["Startup Playbook"]
        E["OpenAI Advanced Pack"] -- "Enforces" --> F["Layered Domain SOPs"]
    end

    subgraph "Code Entity Space (Implementation)"
        B --> G["docs/resources/en/minimal/"]
        D --> H["docs/resources/en/reference/"]
        F --> I["docs/resources/en/openai-advanced/"]
        
        G -- "Loaded by" --> J["Agent System Prompt"]
        H -- "Configures" --> K["init.sh / Shell Environment"]
        I -- "Validates" --> L["evaluator-rubric.md / CI Pipeline"]
    end
```
Sources: [README.md:88-109](), [CLAUDE.md:32-38](), [CLAUDE.md:56-59]()

## Minimal Harness Templates

The **Minimal Harness** is the entry point for any project seeking to improve agent reliability without heavy infrastructure. It focuses on the "Progressive Disclosure" pattern, where a small entry point file links to more detailed documentation only when the agent needs it [CLAUDE.md:57-57]().

Key components include:
*   **`AGENTS.md` & `CLAUDE.md`**: The primary entry points for the agent to understand project rules and available commands [CLAUDE.md:1-28]().
*   **`feature_list.json`**: A structured schema for defining task scope and "Definition of Done" [README.md:101-106]().
*   **`init.sh`**: A lifecycle script to ensure the agent starts in a known-good state [README.md:103-103]().
*   **`session-handoff.md`**: A template for maintaining continuity across multiple LLM context windows [README.md:105-105]().

For details, see [Minimal Harness Templates](#5.1).

Sources: [README.md:91-107](), [CLAUDE.md:51-59]()

## Reference Guides and OpenAI Advanced Pack

For complex repositories, the library provides advanced architectural patterns and verification strategies. These resources are modeled after the high-investment harnesses used by research labs to achieve qualitative shifts in agent performance [README.md:53-57]().

### The Verification and State Pipeline

```mermaid
graph LR
    subgraph "Lifecycle Management"
        INIT["init.sh"] --> STATE["claude-progress.md"]
    end

    subgraph "Verification Loop"
        STATE --> TEST["npm run test"]
        TEST --> LINT["npm run check"]
        LINT --> EVAL["evaluator-rubric.md"]
    end

    subgraph "Persistence"
        EVAL --> HANDOFF["session-handoff.md"]
        HANDOFF --> GIT["git commit"]
    end

    style INIT stroke-dasharray: 5 5
    style EVAL stroke-width:2px
```
Sources: [README.md:60-77](), [CLAUDE.md:21-28](), [CLAUDE.md:56-59]()

### Advanced Pack Highlights
*   **Initializer Playbook**: A step-by-step guide for agents to "boot up" in a new repository, including method mapping and prompt calibration.
*   **Layered Domain Architecture SOPs**: Standards for maintaining clean separation between Main, Preload, and Renderer processes in Electron-based applications [CLAUDE.md:40-49]().
*   **Quality Scoring**: The `evaluator-rubric.md` provides a structured way for a secondary "Evaluator" agent to grade the "Generator" agent's work, preventing premature declarations of victory [README.md:121-121]().

For details, see [Reference Guides and OpenAI Advanced Pack](#5.2).

Sources: [README.md:119-124](), [CLAUDE.md:32-38](), [docs/en/projects/index.md:13-13]()

## Library Structure Overview

The resources are organized to support both English and Chinese practitioners, ensuring that the harness files remain "agent-readable" regardless of the primary language of the developers [CLAUDE.md:60-63]().

| Category | Key Files | Purpose |
| :--- | :--- | :--- |
| **Templates** | `AGENTS.md`, `feature_list.json`, `init.sh` | Core harness scaffolding for new projects. |
| **State** | `claude-progress.md`, `session-handoff.md` | Persistence of task status across context resets. |
| **Verification** | `evaluator-rubric.md`, `clean-state-checklist.md` | Ensuring "Definition of Done" is met via proof. |
| **Advanced** | `layered-architecture.md`, `method-map.md` | SOPs for complex system-of-record applications. |

Sources: [README.md:88-109](), [CLAUDE.md:30-38](), [CLAUDE.md:51-59]()

---

# Page: Minimal Harness Templates

# Minimal Harness Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/harness-creator/templates/agents.md](skills/harness-creator/templates/agents.md)
- [skills/harness-creator/templates/feature-list.json](skills/harness-creator/templates/feature-list.json)
- [skills/harness-creator/templates/init.sh](skills/harness-creator/templates/init.sh)
- [skills/harness-creator/templates/progress.md](skills/harness-creator/templates/progress.md)

</details>



The Minimal Harness Template pack provides a standardized set of files designed to bridge the **Capability Gap** and the **Verification Gap** when working with AI agents. These templates establish a "system of record" for the agent, ensuring that session state, feature progress, and environmental health are explicitly managed rather than left to the agent's fluctuating context window.

## Template Ecosystem Overview

The templates are organized into three functional categories: **Instructional Foundation**, **State Tracking**, and **Lifecycle Management**.

### Instructional Foundation
*   `AGENTS.md`: The primary entry point and "Constitution" for the agent. It defines the startup workflow and hard constraints.
*   `CLAUDE.md`: Specialized instructions optimized for the Claude 3.5 Sonnet model (often used in tools like Cursor or Anthropic's Workbench).

### State Tracking
*   `feature_list.json`: A machine-readable source of truth for project scope and progress.
*   `progress.md` (or `claude-progress.md`): A human-readable log of session-specific activity and decision-making.

### Lifecycle Management
*   `init.sh`: The "Single Source of Truth" for environment health.
*   `session-handoff.md`: Used for transferring context between long-running development sessions.
*   `clean-state-checklist.md`: Ensures the repository is in a deterministic state for the next session.
*   `evaluator-rubric.md`: Defines objective criteria for verifying complex behaviors (e.g., LLM output quality).

---

## Startup and Lifecycle Flow

The following diagram illustrates how an agent interacts with the harness templates from the moment a session begins until it concludes.

### Agent-Harness Interaction Pipeline
```mermaid
graph TD
    subgraph "Phase 1: Bootstrap"
        A["Agent Starts Session"] --> B["Read AGENTS.md"]
        B --> C["Execute init.sh"]
        C --> D{"Healthy?"}
        D -- "No" --> E["Repair Environment"]
        E --> C
    end

    subgraph "Phase 2: Context Loading"
        D -- "Yes" --> F["Read feature_list.json"]
        F --> G["Read progress.md"]
        G --> H["Select 'not-started' Feature"]
    end

    subgraph "Phase 3: Implementation & Verification"
        H --> I["Code Implementation"]
        I --> J["Run Verification (init.sh)"]
        J --> K{"Tests Pass?"}
        K -- "No" --> I
    end

    subgraph "Phase 4: State Persistence"
        K -- "Yes" --> L["Update feature_list.json"]
        L --> M["Update progress.md"]
        M --> N["Session Handoff / Commit"]
    end
```
**Sources:** [skills/harness-creator/templates/agents.md:5-16](), [skills/harness-creator/templates/init.sh:4-11]()

---

## Core Template Implementation

### 1. AGENTS.md: The Operational Framework
This file acts as the agent's "Rules of Engagement." It mandates a specific sequence of operations to prevent the agent from hallucinating project state or ignoring environmental failures.

*   **Startup Workflow**: Forces the agent to confirm the working directory and run `init.sh` before writing code [skills/harness-creator/templates/agents.md:9-14]().
*   **Working Rules**: Enforces "One feature at a time" and requires verification before claiming a task is complete [skills/harness-creator/templates/agents.md:20-24]().
*   **Definition of Done (DoD)**: Provides a checklist that includes implementation, verification, evidence recording, and maintaining a restartable state [skills/harness-creator/templates/agents.md:33-40]().

### 2. feature_list.json: The Scope Controller
This JSON structure provides a strictly typed representation of the project's roadmap. By using a structured format, the agent can easily parse dependencies and update statuses without the ambiguity of natural language lists.

| Field | Description | Implementation Example |
| :--- | :--- | :--- |
| `id` | Unique identifier for the feature | `"feat-001"` |
| `name` | Short human-readable name | `"Document Chunking"` |
| `dependencies` | Array of IDs that must be completed first | `["feat-001"]` |
| `status` | Current state: `not-started`, `in-progress`, or `done` | `"not-started"` |
| `evidence` | Shell output or test results proving completion | `"npm test passed (12 tests)"` |

**Sources:** [skills/harness-creator/templates/feature-list.json:1-44]()

### 3. init.sh: The Verification Anchor
The `init.sh` script is the programmatic equivalent of the "Verification Subsystem." It collapses complex setup and testing steps into a single command that returns a binary success/failure signal.

```bash
#!/bin/bash
set -e # Exit immediately if a command fails

npm install
npm run check # Linting and Type-checking
npm test      # Unit and Integration tests
npm run build # Build verification
```
**Sources:** [skills/harness-creator/templates/init.sh:1-11]()

---

## State Persistence and Continuity

The `progress.md` file serves as the **State Subsystem's** memory. It bridges the gap between sessions, allowing a new agent instance to understand the "Why" behind recent changes, not just the "What."

### Data Flow: Session Continuity
The diagram below shows how state transitions from the "Natural Language Space" (Agent's thoughts) to the "Code Entity Space" (Files on disk).

```mermaid
graph LR
    subgraph "Natural Language Space (Agent Context)"
        T1["Thought: 'I need to fix the PDF parser'"]
        T2["Decision: 'Using library X instead of Y'"]
    end

    subgraph "Code Entity Space (Harness Files)"
        P["progress.md"]
        F["feature_list.json"]
        C["git commit"]
    end

    T1 --> P
    T2 --> P
    P -.->|"summarizes to"| F
    P -.->|"documented in"| C
```

**Key Sections in `progress.md`:**
*   **Active Feature**: Links the current work to a specific ID in `feature_list.json` [skills/harness-creator/templates/progress.md:7]().
*   **Decisions Made**: Captures architectural choices and alternatives considered to prevent "context circularity" (where agents repeat failed attempts) [skills/harness-creator/templates/progress.md:32-37]().
*   **Evidence of Completion**: Records specific command outputs (e.g., `npm test` results) to provide a verifiable audit trail [skills/harness-creator/templates/progress.md:43-48]().

**Sources:** [skills/harness-creator/templates/progress.md:1-52]()

---

## When to Use Each Template

| File | Use Case | Frequency |
| :--- | :--- | :--- |
| `AGENTS.md` | New project setup or onboarding a new agent. | Once per project. |
| `init.sh` | Every time a session starts or a feature is finished. | Multiple times per hour. |
| `feature_list.json` | When planning the roadmap or completing a milestone. | Once per feature. |
| `progress.md` | Throughout a coding session to track micro-tasks. | Continuous. |
| `evaluator-rubric.md` | When building LLM-based features (e.g., RAG, Summarization). | Once per complex feature. |
| `session-handoff.md` | When the current agent is hitting context limits and needs a refresh. | Once per 2-4 hours. |

**Sources:** [skills/harness-creator/templates/agents.md:26-31](), [skills/harness-creator/templates/init.sh:13-18]()

---

# Page: Reference Guides and OpenAI Advanced Pack

# Reference Guides and OpenAI Advanced Pack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/repo-reader.ts](docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/repo-reader.ts)
- [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/system-of-record-checklist.md](docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/system-of-record-checklist.md)
- [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md](docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md)

</details>



This page documents the high-level reference materials and the **OpenAI Advanced Pack** included in the Resource Library. These assets are designed to transition a repository from a simple collection of code into a **System of Record (SoR)**—an environment where an AI agent can operate with high autonomy by finding all necessary architectural, procedural, and state information within the codebase itself [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:6-10]().

## The Reference Guide Framework

The reference guides provide the "map" for the agent. In the Harness Engineering methodology, information that does not exist in the repository does not exist for the agent [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:16-18](). The reference folder contains standardized playbooks to reduce the "Discovery Cost"—the context budget an agent burns just trying to find information [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:61-61]().

### Core Components
1.  **Coding-Agent Startup Flow**: A sequence of operations for new sessions to synchronize with the current repository state.
2.  **Initializer Playbook**: Instructions for bootstrapping a new project harness from scratch.
3.  **Method Map**: A directory-level guide that links business logic to specific file paths.
4.  **Prompt Calibration**: Rubrics for adjusting agent temperature and system prompts based on task complexity.

### Repository Discoverability Scoring
To verify if a repository is a functional System of Record, the `repo-reader.ts` utility calculates a **Discoverability Score** based on the presence of specific harness entities [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/repo-reader.ts:23-30]().

**System of Record Validation Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        R["repo-reader.ts"]
        C1["AGENTS.md / CLAUDE.md"]
        C2["docs/architecture.md"]
        C3["feature_list.json"]
        C4["PROGRESS.md"]
    end

    subgraph "Natural Language Space"
        Q1["What is this system?"]
        Q2["How is it organized?"]
        Q3["Where are we now?"]
        Q4["How do I continue?"]
    end

    R -- "scans for" --> C1
    R -- "scans for" --> C2
    R -- "scans for" --> C3
    R -- "scans for" --> C4

    C1 -. "Answers" .-> Q1
    C2 -. "Answers" .-> Q2
    C3 -. "Answers" .-> Q3
    C4 -. "Answers" .-> Q4
    
    Q1 & Q2 & Q3 & Q4 --> Grade["Discoverability Grade (A-F)"]
```
Sources: [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/repo-reader.ts:30-126](), [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:39-52]()

---

## OpenAI Advanced Pack

The `openai-advanced/` pack is a specialized implementation of the "Repo as Spec" principle. It is optimized for long-running agent tasks where "Context Anxiety" (the risk of the agent losing track of the goal) is high.

### Layered Domain Architecture SOPs
The pack enforces a strict separation of concerns to ensure that the agent can modify one part of the system without unintended side effects in another. It follows the principle that **knowledge lives next to code** [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:67-68]().

| Entity | Location | Role for Agent |
| :--- | :--- | :--- |
| `AGENTS.md` | Root | The "Landing Page"; contains run commands and hard constraints [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:79-79](). |
| `ARCHITECTURE.md` | `src/domain/` | Defines layer-specific architecture decisions [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:82-83](). |
| `CONSTRAINTS.md` | `src/db/` | Hard constraints for database operations [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:85-86](). |
| `PROGRESS.md` | Root | Durable state for multi-session continuity [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:88-88](). |

### Quality Scoring and Verification
The pack includes a `System of Record Checklist` used to evaluate if an agent can "cold-start" without human intervention [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/system-of-record-checklist.md:1-12]().

**Agent Cold-Start Sequence**
```mermaid
sequenceDiagram
    participant A as AI Agent
    participant S as System of Record (Repo)
    participant V as Verification Layer

    Note over A, S: Session Initialization
    A->>S: Read AGENTS.md
    S-->>A: Provides Entry Points & Tools
    A->>S: Read PROGRESS.md
    S-->>A: Provides Last Known State
    
    Note over A, V: Task Execution
    A->>V: Execute `npm test` or `init.sh`
    V-->>A: Validation Result
    
    Note over A, S: Session Handoff
    A->>S: Update PROGRESS.md
    A->>S: Write Session Notes
```
Sources: [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:39-52](), [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/repo-reader.ts:81-92]()

### Implementation Detail: The `repo-reader.ts` Scoring Logic
The `repo-reader.ts` script implements a scoring system to quantify the "Knowledge Visibility Gap" [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md:58-58](). It looks for specific patterns:
*   **Agent Instructions**: `AGENTS.md` or `CLAUDE.md` (15 pts) [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/repo-reader.ts:31-40]().
*   **Architecture Docs**: `ARCHITECTURE.md` or `design.md` (15 pts) [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/repo-reader.ts:55-66]().
*   **Feature Tracking**: `feature_list.json` or `tasks.json` (15 pts) [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/repo-reader.ts:68-79]().
*   **Continuity**: `HANDOFF.md` or `PROGRESS.md` (15 pts) [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/repo-reader.ts:81-92]().

A score above 90% indicates the repository is a "Strong System of Record," meaning the agent has a high probability of completing complex tasks without asking for external clarification [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/repo-reader.ts:174-174]().

Sources:
- [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md]()
- [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/repo-reader.ts]()
- [docs/en/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/code/system-of-record-checklist.md]()

---

# Page: Documentation Site Infrastructure

# Documentation Site Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/.vitepress/theme/index.js](docs/.vitepress/theme/index.js)
- [docs/.vitepress/theme/style.css](docs/.vitepress/theme/style.css)
- [docs/en/index.md](docs/en/index.md)
- [docs/index.md](docs/index.md)
- [docs/zh/index.md](docs/zh/index.md)

</details>



This section provides a high-level overview of the technical infrastructure powering the **Learn Harness Engineering** documentation site. The site is built using **VitePress**, a Vue-powered static site generator, and is heavily customized to support multi-language content (i18n), complex architectural diagrams via Mermaid, and automated PDF generation for course materials.

The infrastructure is designed to provide a seamless reading experience across English and Chinese locales while maintaining a consistent "Anthropic-style" aesthetic that reflects the engineering-heavy nature of the curriculum.

## System Architecture Overview

The documentation site operates as a static web application deployed to GitHub Pages. The following diagram illustrates how the core configuration, custom theme, and content layers interact within the VitePress framework.

### Site Structure and Entity Mapping

```mermaid
graph TD
    subgraph "Configuration Space"
        CONFIG["config.mts"]
        NAV_EN["enLectureItems / enProjectItems"]
        NAV_ZH["zhLectureItems / zhProjectItems"]
    end

    subgraph "Theme & Presentation Space"
        THEME_INDEX["theme/index.js"]
        THEME_CSS["theme/style.css"]
        MERMAID_VIEWER["Mermaid Viewer Logic"]
    end

    subgraph "Content Space (docs/)"
        ROOT_INDEX["docs/index.md (Redirector)"]
        EN_DIR["docs/en/ (English Content)"]
        ZH_DIR["docs/zh/ (Chinese Content)"]
    end

    CONFIG --> NAV_EN
    CONFIG --> NAV_ZH
    CONFIG --> THEME_INDEX
    THEME_INDEX --> THEME_CSS
    THEME_INDEX --> MERMAID_VIEWER
    
    ROOT_INDEX -->|Navigator Language| EN_DIR
    ROOT_INDEX -->|Navigator Language| ZH_DIR
    
    EN_DIR -.->|Sidebar Mapping| NAV_EN
    ZH_DIR -.->|Sidebar Mapping| NAV_ZH
```

**Sources:**
- `docs/.vitepress/config.mts` [5-81]() (Navigation and Config)
- `docs/.vitepress/theme/index.js` [1-22]() (Theme Entry)
- `docs/index.md` [5-14]() (Locale Redirector)

---

## Core Components

### VitePress Configuration and i18n
The site uses a centralized configuration file to manage dual-language support. It defines distinct sidebars and navigation bars for English (`en`) and Chinese (`zh`) locales. A specialized script in the root `index.md` detects the user's browser language and redirects them to the appropriate sub-directory.

For details on navigation structures and locale settings, see **[VitePress Configuration and Navigation](#6.1)**.

### Custom Theme and Mermaid Viewer
The visual identity is defined by a custom theme that utilizes specific typography (Inter, JetBrains Mono, and Newsreader) and a brand palette centered around a signature orange (`#D95C41`). A significant feature of the theme is the **Mermaid Diagram Viewer**, which allows users to click on any architectural diagram to open it in a high-resolution, interactive modal with zoom and pan capabilities.

For details on CSS variables and the diagram serialization pipeline, see **[Custom Theme and Mermaid Viewer](#6.2)**.

### Build Scripts and Automation
The repository includes a suite of TypeScript-based automation scripts located in the `scripts/` directory. These tools handle complex tasks such as:
*   **PDF Generation:** Using Playwright to render documentation pages into high-quality PDFs for offline reading.
*   **Screenshot Capture:** Automatically generating visual assets for the project READMEs.
*   **Deployment:** GitHub Actions workflows that trigger site builds and asset releases.

For details on the automation pipeline, see **[Build Scripts and Automation](#6.3)**.

---

## Technical Specifications

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Framework** | VitePress | Static site generation and Markdown rendering |
| **Diagrams** | Mermaid.js | Architectural and flow diagrams |
| **Styling** | CSS Variables | Anthropic-inspired "Claude Docs" aesthetic |
| **i18n** | VitePress Locales | Root-level redirection and language-specific sidebars |
| **Automation** | Playwright / Node.js | PDF export and screenshot capturing |

### Data Flow: Locale Redirection

The following diagram shows the logic within `docs/index.md` that handles the initial entry point for users.

```mermaid
sequenceDiagram
    participant U as User Browser
    participant R as docs/index.md
    participant C as config.mts

    U->>R: Request /
    Note over R: Check navigator.language
    alt language starts with "zh"
        R->>U: Redirect to /zh/
    else default
        R->>U: Redirect to /en/
    end
    U->>C: Load Locale Config
    C->>U: Render Sidebar & Nav
```

**Sources:**
- `docs/index.md` [5-13]() (Redirection Logic)
- `docs/.vitepress/config.mts` [124-141]() (Locale Definitions)

---

## Child Pages

*   **[VitePress Configuration and Navigation](#6.1)**: Deep dive into `config.mts`, sidebar arrays, and the locale mapping system.
*   **[Custom Theme and Mermaid Viewer](#6.2)**: Technical details of the `theme/` directory, including the `serializeMermaidSvg` function and zoom/pan modal logic.
*   **[Build Scripts and Automation](#6.3)**: Documentation for the Playwright-based PDF exporter and GitHub Actions deployment workflows.

---

# Page: VitePress Configuration and Navigation

# VitePress Configuration and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/index.md](docs/en/index.md)
- [docs/index.md](docs/index.md)
- [docs/zh/index.md](docs/zh/index.md)

</details>



This page details the technical implementation of the documentation site's infrastructure. The site is built using VitePress, configured to support a dual-language (English and Chinese) curriculum with integrated Mermaid diagrams for architectural visualization.

## Core Configuration and Brand Identity

The documentation site is configured via `docs/.vitepress/config.mts`. It defines the base path for GitHub Pages deployment and establishes the visual brand identity through a custom SVG logo.

| Property | Value / Implementation | Source |
| :--- | :--- | :--- |
| **Base URL** | `/learn-harness-engineering/` | [docs/.vitepress/config.mts:5-5]() |
| **Brand Logo** | Inline SVG with stroke color `#D95C41` | [docs/.vitepress/config.mts:6-6]() |
| **Social Link** | GitHub Repository Tree | [docs/.vitepress/config.mts:7-7]() |
| **Search** | Local provider enabled | [docs/.vitepress/config.mts:97-99]() |
| **Clean URLs** | Enabled (removes `.html` extension) | [docs/.vitepress/config.mts:89-89]() |

The `brandLogo` is utilized both in the HTML `<head>` as a favicon and within the `themeConfig` for the navigation bar [docs/.vitepress/config.mts:92-96]().

**Sources:**
- [docs/.vitepress/config.mts:1-101]()

---

## Internationalization (i18n) and Routing

The site implements a robust i18n structure using VitePress locales. The root of the documentation performs a client-side redirect based on the user's browser language.

### Root Redirect Logic
The file `docs/index.md` contains a `<script setup>` block that executes in the browser to route users to the appropriate language sub-directory.

**Language Redirection Flow**
Title: Locale-based Root Redirection
```mermaid
graph TD
    A["User visits /"] --> B{"window !== 'undefined'?"}
    B -- "Yes" --> C["Get navigator.language"]
    C --> D{"Starts with 'zh'?"}
    D -- "Yes" --> E["Target: /zh/"]
    D -- "No" --> F["Target: /en/"]
    E --> G["window.location.replace(target)"]
    F --> G
    B -- "No (SSR)" --> H["Render Spinner/Loading"]
```
**Sources:**
- [docs/index.md:5-14]()
- [docs/index.md:41-46]()

### Locale Configuration
The `config.mts` defines two primary locales: `root` (English) and `zh` (Chinese). Each locale has its own `themeConfig` including navigation bars and sidebars [docs/.vitepress/config.mts:124-140]().

---

## Navigation and Sidebar Structure

Navigation is categorized into four main sections: Lectures, Projects, Library (Resources), and Skills. These are mapped to specific arrays of items to ensure consistency across the sidebar and navigation menus.

### Sidebar Data Mapping
The configuration uses predefined arrays to populate the sidebars for both languages:
*   **Lectures:** `enLectureItems` / `zhLectureItems` [docs/.vitepress/config.mts:9-23](), [docs/.vitepress/config.mts:46-60]()
*   **Projects:** `enProjectItems` / `zhProjectItems` [docs/.vitepress/config.mts:25-33](), [docs/.vitepress/config.mts:62-70]()
*   **Resources:** `enResourceItems` / `zhResourceItems` [docs/.vitepress/config.mts:35-40](), [docs/.vitepress/config.mts:72-77]()

### Navigation Entity Relationship
Title: Navigation and Sidebar Entity Mapping
```mermaid
classDiagram
    class VitePressConfig {
        +base: string
        +locales: Object
    }
    class LocaleConfig {
        +label: string
        +lang: string
        +themeConfig: ThemeConfig
    }
    class ThemeConfig {
        +nav: NavItem[]
        +sidebar: SidebarGroup[]
    }
    VitePressConfig *-- LocaleConfig : "root / zh"
    LocaleConfig *-- ThemeConfig
    ThemeConfig o-- "enLectureItems" : "Maps to /en/lectures/"
    ThemeConfig o-- "enProjectItems" : "Maps to /en/projects/"
    ThemeConfig o-- "zhLectureItems" : "Maps to /zh/lectures/"
    ThemeConfig o-- "zhProjectItems" : "Maps to /zh/projects/"
```
**Sources:**
- [docs/.vitepress/config.mts:9-81]()
- [docs/.vitepress/config.mts:124-140]()

---

## Mermaid Integration

The site uses `vitepress-plugin-mermaid` to render technical diagrams directly from markdown code blocks.

### Plugin Configuration
The configuration is wrapped in `withMermaid()` [docs/.vitepress/config.mts:83](). Global styles for diagrams are defined in the `mermaid` property of the config:
*   **Theme:** `base` [docs/.vitepress/config.mts:109]()
*   **Colors:** Primary background `#F4F3EE`, Border `#D1D1D1`, Text `#1A1A1A` [docs/.vitepress/config.mts:111-113]()
*   **Typography:** Inter, sans-serif, 18px [docs/.vitepress/config.mts:115-116]()
*   **Layout:** Node spacing of 40 and rank spacing of 56 [docs/.vitepress/config.mts:119-120]()

### Markdown Usage
Diagrams are embedded in markdown files (e.g., `docs/en/index.md`) using the `mermaid` language identifier. These diagrams visualize the Harness Engineering lifecycle, such as the flow from `AGENTS.md` through `init.sh` to the final `claude-progress.md` handoff [docs/en/index.md:34-51]().

**Sources:**
- [docs/.vitepress/config.mts:3-3]()
- [docs/.vitepress/config.mts:108-123]()
- [docs/en/index.md:34-51]()

---

## Markdown and Theming

The site uses specific syntax highlighting and excludes temporary files from the build process.

*   **Syntax Highlighting:** Uses `github-light` and `github-dark` themes for code blocks [docs/.vitepress/config.mts:103-106]().
*   **Exclusions:** The `temp/**` directory is excluded from source processing via `srcExclude` [docs/.vitepress/config.mts:90]().
*   **Link Handling:** `ignoreDeadLinks` is set to `true` to prevent build failures during rapid content iteration [docs/.vitepress/config.mts:91]().

**Sources:**
- [docs/.vitepress/config.mts:84-107]()

---

# Page: Custom Theme and Mermaid Viewer

# Custom Theme and Mermaid Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.vitepress/theme/index.js](docs/.vitepress/theme/index.js)
- [docs/.vitepress/theme/style.css](docs/.vitepress/theme/style.css)

</details>



This page documents the custom UI implementation for the Learn Harness Engineering documentation site. It covers the visual design system, typography, and the specialized interactive Mermaid diagram viewer that enables technical exploration of complex harness architectures.

## Visual Design System

The site utilizes a custom VitePress theme designed to mimic high-quality technical documentation (inspired by the Anthropic/Claude style). The theme is defined primarily through CSS variables and global typography overrides.

### Brand Palette and CSS Variables
The theme defines a distinct "Harness Orange" brand palette and a soft, paper-like background for light mode.

| Variable | Light Mode Value | Dark Mode Value | Purpose |
| :--- | :--- | :--- | :--- |
| `--vp-c-bg` | `#FAF9F5` | `#1A1A1A` | Main page background |
| `--vp-c-brand-1` | `#D95C41` | `#E07A64` | Primary brand color (Orange) |
| `--vp-sidebar-bg-color`| `#F4F3EE` | `#141414` | Sidebar background |
| `--vp-c-text-1` | `#1A1A1A` | `#E5E5E5` | Primary body text |

Sources: [docs/.vitepress/theme/style.css:5-55]()

### Typography
The typography system uses a three-font stack to differentiate between content types:
*   **Inter**: Used for UI elements, navigation, and base body text [docs/.vitepress/theme/style.css:32-32]().
*   **JetBrains Mono**: Used for all code blocks and inline code snippets [docs/.vitepress/theme/style.css:33-33]().
*   **Newsreader**: A serif font used for `h1` and `h2` headers to provide a "long-form essay" feel [docs/.vitepress/theme/style.css:64-77]().

### Component Styling
*   **Feature Cards**: Custom hover effects on the homepage (`.VPFeature`) include a slight vertical translation and a soft brand-colored shadow [docs/.vitepress/theme/style.css:190-201]().
*   **Sidebar**: The sidebar is fixed at `296px` and uses `text-wrap: pretty` for long titles, ensuring readability in deep navigation hierarchies [docs/.vitepress/theme/style.css:23-24](), [docs/.vitepress/theme/style.css:238-242]().
*   **Blockquotes**: Styled with a solid brand-colored left border and a soft brand background tint [docs/.vitepress/theme/style.css:104-111]().

Sources: [docs/.vitepress/theme/style.css:1-266]()

## Interactive Mermaid Viewer

To handle the high-density architectural diagrams required for Harness Engineering, the site implements a custom interactive viewer. This viewer allows users to expand Mermaid diagrams into a full-screen modal with zoom and pan capabilities.

### Serialization Pipeline
When a user clicks a Mermaid diagram, the system serializes the SVG to ensure it renders correctly within the modal context.

**Mermaid Serialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (User Action)"
        User["User clicks .mermaid-container"]
    end

    subgraph "Code Entity Space (Implementation)"
        Trigger["openMermaidViewer(svg)"]
        Serialize["serializeMermaidSvg(svg)"]
        Stage["mermaidViewerStage"]
        CSS["mermaid-viewer--is-open"]
    end

    User --> Trigger
    Trigger --> Serialize
    Serialize -->|XMLSerializer| Stage
    Stage -->|Toggle Class| CSS
```
Sources: [docs/.vitepress/theme/index.js:147-175](), [docs/.vitepress/theme/index.js:215-245]()

### Key Functions and Classes
The viewer is managed by several key internal functions within the theme entry point:

*   `ensureMermaidViewer()`: Lazily injects the modal HTML (backdrop, toolbar, and stage) into the `document.body` if it doesn't exist [docs/.vitepress/theme/index.js:73-145]().
*   `serializeMermaidSvg(svg)`: Clones the target SVG, ensures `xmlns` attributes are present, and calculates the `viewBox` and natural dimensions for scaling [docs/.vitepress/theme/index.js:147-175]().
*   `setMermaidViewerScale(nextScale)`: Updates the `mermaidViewerStage` dimensions based on a scale factor (clamped between 0.5x and 4x) [docs/.vitepress/theme/index.js:188-213]().

### Accessibility and Controls
The viewer supports multiple input methods for navigating diagrams:
*   **Keyboard**: `Escape` to close, `+`/`=` to zoom in, and `-` to zoom out [docs/.vitepress/theme/index.js:120-128]().
*   **Mouse**: Scroll wheel support with `event.preventDefault()` to prevent background page scrolling while zooming [docs/.vitepress/theme/index.js:130-135]().
*   **Toolbar**: Dedicated UI buttons for zoom-in, zoom-out, and a "Reset 100%" button [docs/.vitepress/theme/index.js:82-87]().

### Integration Logic
The viewer is integrated into the VitePress lifecycle via the `enhanceApp` and `onContentUpdated` hooks.

**Lifecycle Integration**
```mermaid
sequenceDiagram
    participant VP as VitePress Lifecycle
    participant IDX as theme/index.js
    participant DOM as Document Object Model

    VP->>IDX: onContentUpdated()
    IDX->>DOM: querySelectorAll('.mermaid-container')
    loop For each container
        IDX->>DOM: addEventListener('click')
    end
    Note over IDX, DOM: Click triggers ensureMermaidViewer()
```
Sources: [docs/.vitepress/theme/index.js:256-273]()

## Locale Management
The theme includes utility functions to handle the site's internationalization (i18n) requirements, specifically for the navigation bar.

*   `dedupeLocaleMenuLinks()`: Prevents redundant language links from appearing in the mobile and desktop navigation menus [docs/.vitepress/theme/index.js:16-41]().
*   `syncRootLocaleLabel()`: Dynamically updates the "English" or "中文" label in the root navigation based on the current URL path [docs/.vitepress/theme/index.js:52-71]().

Sources: [docs/.vitepress/theme/index.js:16-71]()

---

# Page: Build Scripts and Automation

# Build Scripts and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [.github/workflows/release-course-pdfs.yml](.github/workflows/release-course-pdfs.yml)
- [.gitignore](.gitignore)
- [README-CN.md](README-CN.md)
- [docs/public/screenshots/readme/en-home.png](docs/public/screenshots/readme/en-home.png)
- [get_anthropic_logo.js](get_anthropic_logo.js)
- [scripts/build-course-pdfs.ts](scripts/build-course-pdfs.ts)
- [scripts/capture-readme-screenshots.ts](scripts/capture-readme-screenshots.ts)
- [scripts/export-site-utils.ts](scripts/export-site-utils.ts)

</details>



The `scripts/` directory contains the automation layer for the Learn Harness Engineering project. These scripts handle the transformation of the VitePress-based documentation into portable formats (PDFs), the generation of visual assets for the repository's `README.md`, and shared utilities for managing site metadata. This automation is integrated into GitHub Actions for continuous deployment and release management.

### Overview of Automation Components

| Script | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `build-course-pdfs.ts` | Generates structured coursebook PDFs with custom styling and table of contents. | Playwright, pdf-lib |
| `capture-readme-screenshots.ts` | Automates the capturing of localized site screenshots for the README. | Playwright |
| `export-site-utils.ts` | Shared logic for static serving, route discovery, and file sorting. | Node.js `http`, `fs` |

Sources: [scripts/build-course-pdfs.ts:1-13](), [scripts/capture-readme-screenshots.ts:1-9](), [scripts/export-site-utils.ts:1-18]()

---

## 1. Shared Utilities (`export-site-utils.ts`)

This module serves as the backbone for all build-time scripts. It abstracts the complexities of mapping Markdown source files to VitePress route paths and provides a lightweight HTTP server to serve the production build (`docs/.vitepress/dist`) during PDF or screenshot generation.

### Key Entities and Logic
- **`startStaticServer`**: A function that creates a Node.js `http.Server` to serve files from `distRoot`. It includes a `MIME_TYPES` mapping to ensure correct content headers for CSS, JS, and images [scripts/export-site-utils.ts:87-134]().
- **`discoverCoursePages`**: Scans the `docs/` directory, filters files using `shouldIncludeInCoursePdf`, and sorts them according to a defined `sortWeight` to ensure the PDF follows the intended curriculum order [scripts/export-site-utils.ts:73-85]().
- **Path Mapping**: The utility handles the conversion between physical file paths (e.g., `docs/en/lectures/lecture-01.md`) and site URLs (e.g., `/en/lectures/lecture-01/`) [scripts/export-site-utils.ts:192-202]().

### Data Flow: Route Discovery
The following diagram illustrates how `export-site-utils.ts` processes the file system into a structured list of pages for other scripts.

**Figure 1: Documentation Discovery Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Markdown Files (.md)"]
        B["Curriculum Order"]
    end

    subgraph "Code Entity Space: export-site-utils.ts"
        C["walkMarkdownFiles()"]
        D["shouldIncludeInCoursePdf()"]
        E["sortWeight()"]
        F["CoursePage Object"]
    end

    A --> C
    C --> D
    D --> E
    E --> F
    B -.-> E
```
Sources: [scripts/export-site-utils.ts:73-85](), [scripts/export-site-utils.ts:141-157](), [scripts/export-site-utils.ts:181-190]()

---

## 2. PDF Generation (`build-course-pdfs.ts`)

The PDF generation process uses **Playwright** to render the documentation site in a headless browser. This allows the curriculum to maintain its complex formatting, including Mermaid diagrams and syntax highlighting, in the exported PDF.

### Implementation Details
- **CSS Injection**: The `PDF_EXPORT_CSS` constant is injected into every page to hide UI elements like navigation bars, sidebars, and footers (`.VPNav`, `.VPSidebar`, etc.) [scripts/build-course-pdfs.ts:15-31]().
- **`buildLanguagePdf`**: This function orchestrates the generation for a specific locale. It discovers pages, renders them individually to temporary PDFs, generates a dynamic cover page, and finally merges them using `pdf-lib` [scripts/build-course-pdfs.ts:96-165]().
- **Cover Page**: The `renderCoverPage` function creates a custom HTML document containing a table of contents derived from the `manifest` of discovered pages [scripts/build-course-pdfs.ts:175-253]().

**Figure 2: PDF Build Process**
```mermaid
graph TD
    subgraph "Input"
        Dir["docs/.vitepress/dist"]
    end

    subgraph "build-course-pdfs.ts"
        Srv["startStaticServer()"]
        PW["Playwright Browser"]
        Style["PDF_EXPORT_CSS"]
        Merge["mergePdfs()"]
    end

    Dir --> Srv
    Srv --> PW
    PW -- "Injects" --> Style
    PW -- "Outputs" --> Tmp["Temporary Section PDFs"]
    Tmp --> Merge
    Merge --> Final["learn-harness-engineering-en.pdf"]
```
Sources: [scripts/build-course-pdfs.ts:73-94](), [scripts/build-course-pdfs.ts:114-157](), [scripts/build-course-pdfs.ts:255-258]()

---

## 3. Automated README Screenshots

To keep the `README.md` (and `README-CN.md`) visuals up to date, `capture-readme-screenshots.ts` automates the process of taking high-resolution screenshots of key site areas.

- **Targets**: Defined in `readmeScreenshotTargets`, these include the home page, the first lecture, and the resource library for both English and Chinese [scripts/export-site-utils.ts:46-61]().
- **Execution**: The script starts the static server, navigates to each target URL, and saves the output to `docs/public/screenshots/readme/` [scripts/capture-readme-screenshots.ts:11-35]().

Sources: [scripts/capture-readme-screenshots.ts:19-28](), [scripts/export-site-utils.ts:25-28]()

---

## 4. CI/CD Workflows

The repository uses GitHub Actions to automate documentation deployment and PDF releases.

### GitHub Pages Deployment (`deploy-pages.yml`)
Triggered on every push to the `main` branch.
1. **Environment**: Sets `DOCS_BASE_PATH` to the repository name [deploy-pages.yml:21-22]().
2. **Build**: Runs `npm run docs:build` to generate the VitePress static site [deploy-pages.yml:42]().
3. **Deploy**: Uploads the `docs/.vitepress/dist` directory to GitHub Pages [deploy-pages.yml:44-47]().

### PDF Release Workflow (`release-course-pdfs.yml`)
Triggered manually via `workflow_dispatch` or automatically when a new GitHub Release is published.
1. **Dependency Installation**: Installs Chromium for Playwright [release-course-pdfs.yml:44-45]().
2. **PDF Build**: Executes `npm run pdf:build` [release-course-pdfs.yml:48]().
3. **Asset Upload**: Uses `softprops/action-gh-release` to attach the generated `.pdf` files from `artifacts/pdfs/` to the release [release-course-pdfs.yml:56-71]().

Sources: [.github/workflows/deploy-pages.yml:1-60](), [.github/workflows/release-course-pdfs.yml:1-72]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-pages.yml](.github/workflows/deploy-pages.yml)
- [CLAUDE.md](CLAUDE.md)
- [README-CN.md](README-CN.md)
- [README.md](README.md)
- [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md](docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md)
- [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md](docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md)
- [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md](docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md)
- [docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md](docs/zh/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md)
- [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md](docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md)
- [skills/harness-creator/SKILL.md.en](skills/harness-creator/SKILL.md.en)
- [skills/harness-creator/references/context-engineering-pattern.md](skills/harness-creator/references/context-engineering-pattern.md)
- [skills/harness-creator/references/memory-persistence-pattern.md](skills/harness-creator/references/memory-persistence-pattern.md)
- [skills/harness-creator/references/multi-agent-pattern.md](skills/harness-creator/references/multi-agent-pattern.md)

</details>



This page provides a comprehensive reference for the technical terms, architectural patterns, and domain-specific jargon used within the **Learn Harness Engineering** repository. These definitions bridge the gap between high-level AI safety concepts and the specific TypeScript/Markdown implementations found in the codebase.

## Core Harness Concepts

### Harness
The "Harness" refers to the entire engineering infrastructure surrounding an AI model that makes its execution reliable. It is defined as "everything except the model weights" [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:43-43](). In this repository, the harness is implemented as a set of structured files (e.g., `AGENTS.md`, `init.sh`, `feature_list.json`) that govern the agent's behavior [README.md:81-85]().

### The Five Subsystems
The repository organizes harness engineering into five distinct functional areas [README.md:87-109]():

| Subsystem | Purpose | Key Code Entities |
| :--- | :--- | :--- |
| **Instructions** | Navigation and rules for the agent. | `AGENTS.md`, `CLAUDE.md`, `docs/` |
| **State** | Persistence across sessions. | `progress.md`, `feature_list.json`, `git log` |
| **Verification** | Evidence-based correctness. | `npm run test`, `npm run check`, `evaluator-rubric.md` |
| **Scope** | Boundary control and "Definition of Done". | `feature_list.json`, `AGENTS.md` (Working Rules) |
| **Lifecycle** | Session setup and teardown. | `init.sh`, `session-handoff.md`, `clean-state-checklist.md` |

**Sources:** [README.md:87-123](), [skills/harness-creator/SKILL.md.en:44-52]()

---

## Technical Terms & Jargon

### Capability Gap
The discrepancy between a model's performance on benchmarks (like SWE-bench) and its performance on real-world, ambiguous engineering tasks [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:42-42]().

### Context Anxiety
A behavioral failure mode where an agent, sensing its context window is nearly full, prematurely converges on a sub-optimal solution or skips verification steps to "finish" before losing information [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:20-20](), [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:57-57]().

### Continuity Artifacts
Persistent files designed to allow a new agent session to resume work without "re-exploring" the codebase.
*   **Implementation:** `PROGRESS.md` for task status [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:76-102]().
*   **Implementation:** `DECISIONS.md` for architectural rationale [docs/zh/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md:104-113]().

### Definition of Done (DoD)
A checklist of verifiable conditions (tests, linting, smoke runs) that must be met before an agent is permitted to claim a task is complete [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:47-47](). In the Electron projects, this often includes `npm run check` and `npm run test` [CLAUDE.md:25-26]().

### Progressive Disclosure
A strategy where the agent is initially given a small entry point (e.g., a 50-line `AGENTS.md`) which contains links to more detailed documentation. This prevents "Context Anxiety" by keeping the initial prompt lean [skills/harness-creator/SKILL.md.en:87-90](), [skills/harness-creator/references/context-engineering-pattern.md:23-36]().

### Verification-Validation Dual Gate
A two-stage check:
1.  **Verification:** Did the agent build the thing right? (Tests pass, types check).
2.  **Validation:** Did the agent build the right thing? (End-to-end flow meets user requirement).
**Sources:** [docs/zh/lectures/lecture-09-why-agents-declare-victory-too-early/index.md:42-42]()

---

## System Architecture Diagrams

### From Natural Language to Code Entities
This diagram maps the conceptual "Harness Subsystems" to the specific files and scripts found in the `projects/` and `skills/` directories.

**Harness Mapping: Concept to Code**
```mermaid
graph TD
    subgraph "Natural Language Space (Concepts)"
        C1["Instruction Subsystem"]
        C2["State Subsystem"]
        C3["Verification Subsystem"]
        C4["Lifecycle Subsystem"]
    end

    subgraph "Code Entity Space (Files & Commands)"
        E1["AGENTS.md"]
        E2["CLAUDE.md"]
        E3["feature_list.json"]
        E4["progress.md"]
        E5["npm run test"]
        E6["npm run check"]
        E7["init.sh"]
        E8["session-handoff.md"]
    end

    C1 --> E1
    C1 --> E2
    C2 --> E3
    C2 --> E4
    C3 --> E5
    C3 --> E6
    C4 --> E7
    C4 --> E8

    style E1 stroke-dasharray: 5 5
    style E3 stroke-dasharray: 5 5
    style E7 stroke-dasharray: 5 5
```
**Sources:** [README.md:87-109](), [CLAUDE.md:56-56](), [skills/harness-creator/SKILL.md.en:44-52]()

### Multi-Agent Coordination Flow
In Project 05 and 06, the harness utilizes a multi-agent pattern to prevent "Overconfidence Bias."

**The Planner-Generator-Evaluator Loop**
```mermaid
sequenceDiagram
    participant P as "Planner (AGENTS.md rules)"
    participant G as "Generator (Coding Agent)"
    participant E as "Evaluator (QA Agent/Rubric)"
    participant S as "System (Runtime/Tests)"

    Note over P, S: Session Start (init.sh)
    P->>G: Sprint Contract (Scope + DoD)
    G->>S: Write Code & Run 'npm run test'
    S-->>G: Test Results (Runtime Signals)
    G->>E: Submit for Review
    E->>S: Run 'npm run check' & E2E Tests
    S-->>E: Logs/Evidence
    E-->>G: Feedback Rubric (Pass/Fail)
    Note over G: If Fail: Fix based on Rubric
    Note over G: If Pass: Update feature_list.json
```
**Sources:** [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:40-48](), [docs/zh/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md:123-146](), [skills/harness-creator/SKILL.md.en:183-206]()

---

## Key File Definitions

### `AGENTS.md`
The "Operating Manual" for the agent. It defines the tech stack, directory structure, and specific commands the agent must use [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:67-67](). It serves as the primary routing layer for all other harness files [skills/harness-creator/SKILL.md.en:136-181]().

### `feature_list.json`
A structured JSON file used for **Scope Control**. It tracks the status of every feature (e.g., `todo`, `in-progress`, `done`) and lists dependencies between features to prevent the agent from working on tasks out of order [skills/harness-creator/SKILL.md.en:183-206]().

### `init.sh`
The **Lifecycle Bootstrap** script. It ensures the environment is clean and ready for work by installing dependencies, running initial type checks, and verifying the current state of the repository [skills/harness-creator/SKILL.md.en:208-220]().

### `IPC_CHANNELS`
In the shared Electron foundation (`projects/shared/`), this constant acts as the "Single Source of Truth" for communication between the **Main** and **Renderer** processes, ensuring type safety across the IPC bridge [CLAUDE.md:53-53]().

**Sources:** [CLAUDE.md:42-59](), [skills/harness-creator/SKILL.md.en:134-211]()