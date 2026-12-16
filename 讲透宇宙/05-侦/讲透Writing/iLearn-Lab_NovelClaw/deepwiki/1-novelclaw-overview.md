<!-- source: DeepWiki mcp.deepwiki.com · repo iLearn-Lab/NovelClaw · page 1 NovelClaw Overview · fetched 2026-11-12 -->

# NovelClaw Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README.zh-CN.md
- docs/dynamic-memory.png
- docs/hero.png
- docs/readme-triptych-en.png
- docs/workflow.png

</details>



NovelClaw is a structured long-form fiction writing workspace designed to move beyond simple one-shot prompt interfaces. It provides an inspectable, multi-agent environment where authors can manage ongoing writing sessions, monitor chapter-by-chapter generation, and maintain narrative continuity through editable memory banks and storyboards [README.md:1-28]().

The system is designed for serial writing and complex narrative development, treating long-form fiction as a continuous workspace rather than a single generation event [README.md:72-82]().

## Three-Service Architecture

NovelClaw operates as a distributed system composed of three distinct services that work in tandem to provide identity, ideation, and the core writing environment.

### Service Topology

| Service | Role | Default Port |
|:---|:---|:---|
| **Auth Portal** | Public gateway and identity provider. | `8010` |
| **MultiAgent** | Rapid ideation and parallel agent workflows. | `8011` |
| **NovelClaw** | Core writing workspace and chapter generation engine. | `8012` |

For details on how these services interrelate and the shared environment strategy, see [Architecture and Service Topology](#1.1).

### System Data Flow

The following diagram illustrates the high-level flow from user entry to the final manuscript generation across the three services.

**NovelClaw Service Interaction**
```mermaid
graph TD
    User["User"] --> Portal["Auth Portal (Port 8010)"]
    Portal -->|"/select-mode"| Choice{"Mode Selection"}
    
    Choice -->|Mode A| MA["MultiAgent (Port 8011)"]
    Choice -->|Mode B| NC["NovelClaw (Port 8012)"]
    
    subgraph "NovelClaw Workspace"
        NC --> IC["IdeaCopilotAgent"]
        IC -->|Generate Brief| CE["CompositiveExecutor"]
        CE -->|Iterative Loop| Writer["WriterAgent"]
        Writer -->|Drafts| MS["Manuscript"]
        CE -->|Update| MB["MemorySystem"]
    end
    
    subgraph "Shared Infrastructure"
        DB[("SQLite: app.db")]
        Venv[(".venv-shared")]
    end
    
    Portal -.-> DB
    MA -.-> DB
    NC -.-> DB
```
Sources: [README.md:53-59](), [README.md:131-143](), [README.zh-CN.md:183-189]()

## Key Concepts and Workspace Components

NovelClaw introduces several domain-specific concepts to manage the complexity of long-form writing:

*   **Sessions & Runs:** Work is organized into `IdeaCopilotSession` records for ideation and `GenerationJob` records (Runs) for the actual writing process [apps/novelclaw/local_web_portal/app/models.py:102-132]().
*   **Memory Banks:** A set of 16 specialized `CLAW_BANKS` (e.g., `world_state`, `character_profiles`) that maintain narrative consistency [apps/novelclaw/rag/memory_system.py:15-38]().
*   **Storyboard & Manuscript:** The `Storyboard` acts as the structural outline, while the `Manuscript` provides the final prose surface for review [README.md:86-98]().
*   **Claw Mode:** An autonomous agentic loop powered by `OpenClawManager` that uses tools to plan, research, and draft chapters [apps/novelclaw/workflow/claw_manager.py:22-45]().

For a full definition of these terms and their code implementations, see [Core Concepts and Terminology](#1.2).

## System Integration Map

This diagram bridges the conceptual "Natural Language Space" (how users interact) with the "Code Entity Space" (how the system is implemented).

**Conceptual to Code Mapping**
```mermaid
graph LR
    subgraph "User Interaction (NL Space)"
        Chat["Chat with Assistant"]
        Plan["Story Planning"]
        Draft["Chapter Drafting"]
    end

    subgraph "System Implementation (Code Space)"
        Chat --> IC_Route["/idea-copilot/reply"]
        IC_Route --> IC_Agent["IdeaCopilotAgent"]
        
        Plan --> Storyboard["Storyboard Class"]
        Storyboard --> Analyzer["IdeaAnalyzer"]
        
        Draft --> Executor["CompositiveExecutor"]
        Executor --> OpenClaw["OpenClawManager"]
        OpenClaw --> Tools["CAPABILITY_REGISTRY"]
    end
```
Sources: [apps/novelclaw/local_web_portal/app/main.py:284-310](), [apps/novelclaw/workflow/executor.py:40-60](), [apps/novelclaw/workflow/claw_manager.py:47-80]()

## Project Structure and Navigation

The codebase is organized into three primary applications located in the `apps/` directory:

*   **`apps/auth-portal/`**: Contains the FastAPI logic for user authentication and mode redirection.
*   **`apps/multiagent/`**: Contains the ideation-focused workspace.
*   **`apps/novelclaw/`**: The primary writing workspace, including:
    *   `local_web_portal/`: The FastAPI backend and Jinja2 templates.
    *   `workflow/`: The core generation logic and orchestrators.
    *   `agents/`: Specialized LLM agent definitions.
    *   `rag/`: Memory and retrieval systems.

For infrastructure details such as Nginx configurations and systemd units, refer to the `infra/` directory [README.md:120-121]().

Sources: [README.md:145-151](), [README.zh-CN.md:63-75]()

---

