<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/autonovel · page 5 Configuration and Infrastructure · fetched 2026-11-12 -->

# Configuration and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitignore
- .python-version
- pyproject.toml

</details>



The `autonovel` framework is designed to operate as a robust, stateful pipeline that transforms a seed concept into a fully typeset novel and audiobook. Its infrastructure relies on a tiered LLM strategy, a git-based versioning system for state recovery, and a strict environment configuration to manage various API integrations.

### System Infrastructure Overview

The system architecture bridges high-level creative goals with low-level execution through three primary layers:
1.  **Environment Layer**: Manages API keys and model selection for different pipeline roles (Writer, Judge, Reviewer).
2.  **State Layer**: Tracks progress via `state.json` and logs performance metrics to `results.tsv`.
3.  **Persistence Layer**: Uses Git as a mechanism for atomic rollbacks and branch-per-novel isolation.

The following diagram illustrates how these infrastructure components interact during a typical pipeline execution:

**Infrastructure Component Interaction**
```mermaid
graph TD
    subgraph "Runtime Environment"
        ENV[".env"] --> |"load_dotenv()"| CFG["Environment Config"]
        PYP["pyproject.toml"] --> |"uv sync"| VENV[".venv (Python 3.12)"]
    end

    subgraph "State & Persistence"
        ST["state.json"] <--> |"load_state / save_state"| RP["run_pipeline.py"]
        RP --> |"git_add_commit"| GIT["Git Repository"]
        RP --> |"git_reset_hard"| GIT
        RP --> |"Append Metrics"| TSV["results.tsv"]
    end

    subgraph "External Services"
        CFG --> |"ANTHROPIC_API_KEY"| CL["Anthropic API"]
        CFG --> |"FAL_KEY"| FAL["Fal.ai (Nano Banana)"]
        CFG --> |"ELEVENLABS_API_KEY"| EL["ElevenLabs API"]
    end

    RP -.-> |"Orchestrates"| ENV
```
**Sources:** [.env.example:1-21](), [pyproject.toml:1-10](), [.python-version:1-1]().

---

### Environment and API Configuration

The project uses a `.env` file to manage sensitive credentials and model routing. A key architectural decision in `autonovel` is the **Tiered Model Strategy**, which assigns different LLM models to specific tasks based on the required reasoning depth and cost-efficiency.

*   **Writer Model**: Typically Claude 3.5 Sonnet, used for high-volume drafting and initial revisions.
*   **Judge Model**: Used for objective evaluation of chapters and foundation documents.
*   **Review Model**: Typically Claude 3 Opus, reserved for Phase 3b to perform deep prose-level analysis and literary criticism.

For a detailed breakdown of environment variables and model tiers, see **[Environment and API Configuration](#5.1)**.

**Sources:** [.env.example:4-11]().

---

### State Management and Git Integration

The pipeline is designed to be "interrupt-resume" capable. Infrastructure for this is handled by two primary mechanisms:

1.  **State Tracking**: The `state.json` file serves as the source of truth for the current progress. It tracks the current `phase`, `iteration`, and various quality scores (e.g., `foundation_score`, `novel_score`).
2.  **Git-as-Database**: The system treats the Git history as a database of "known-good" states. When an iteration fails to meet the quality threshold (e.g., a chapter score is too low), the pipeline invokes `git_reset_hard` to revert the workspace to the last successful state before retrying.

For details on the state schema and the branch-per-novel workflow, see **[State Management and Git Integration](#5.2)**.

**Sources:** [.gitignore:1-11]().

---

### Dependency and Runtime Management

The project specifies **Python 3.12** as the required runtime. Dependency management is handled via `pyproject.toml`, focusing on minimal core dependencies to ensure stability across long-running pipeline executions.

| Component | Specification | Purpose |
| :--- | :--- | :--- |
| **Runtime** | Python 3.12 | Core execution environment [[.python-version:1-1]()] |
| **HTTP Client** | `httpx` | Asynchronous communication with LLM and Media APIs [[pyproject.toml:7-7]()] |
| **Config** | `python-dotenv` | Environment variable management [[pyproject.toml:8-8]()] |
| **Ignored Files** | `eval_logs/`, `edit_logs/`, `*.pdf` | Artifacts excluded from state tracking to keep repo size manageable [[.gitignore:1-10]()] |

**Sources:** [pyproject.toml:1-10](), [.python-version:1-1](), [.gitignore:1-11]().

---

