<!-- source: DeepWiki mcp.deepwiki.com · repo xuanyustudio/LocalMiniDrama · page 7 OpenClaw Skill Integration · fetched 2026-11-12 -->

# OpenClaw Skill Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- openclaw-skill/README.md
- openclaw-skill/SKILL.md
- openclaw-skill/skill.json
- openclaw-skill/tools.json

</details>



The `openclaw-skill/` directory provides a natural-language control interface for LocalMiniDrama via the **OpenClaw (小龙虾)** agent framework. This integration allows users to manage the entire short-drama production pipeline—from scriptwriting to final video merging—using conversational commands instead of the graphical user interface.

### Overview of Integration
The OpenClaw skill acts as a bridge between the user's intent (e.g., "Create a martial arts drama about a young hero") and the LocalMiniDrama backend API. It leverages a manifest-driven approach to define triggers, configuration, and tool requirements.

### Skill Components
The integration consists of four primary files:
*   **`SKILL.md`**: The core logic file containing YAML frontmatter for metadata and a comprehensive guide for the LLM on how to call backend APIs [openclaw-skill/SKILL.md:1-25]().
*   **`skill.json`**: The manifest file that registers the skill name, version, and required configuration items within the OpenClaw environment [openclaw-skill/skill.json:1-27]().
*   **`tools.json`**: Defines the functional capabilities available to the agent, specifically `http` for API communication and `memory` for context retention [openclaw-skill/tools.json:1-13]().
*   **`README.md`**: Installation and configuration instructions for developers [openclaw-skill/README.md:1-49]().

### Natural Language to Code Mapping

The following diagram illustrates how natural language triggers are mapped to specific backend service categories and code entities.

**Trigger to Service Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        T1["'帮我写剧本' (Write a script)"]
        T2["'生成角色' (Generate characters)"]
        T3["'批量出图' (Batch generate images)"]
        T4["'合成视频' (Merge video)"]
    end

    subgraph "Code Entity Space (Backend API)"
        API_STORY["/api/v1/generation/story"]
        API_CHAR["/api/v1/generation/characters"]
        API_IMG["/api/v1/storyboards/batch-generate-images"]
        API_MERGE["/api/v1/episodes/:id/merge"]
    end

    T1 --> API_STORY
    T2 --> API_CHAR
    T3 --> API_IMG
    T4 --> API_MERGE
```
Sources: [openclaw-skill/SKILL.md:5-5](), [openclaw-skill/SKILL.md:83-104](), [openclaw-skill/SKILL.md:172-177](), [openclaw-skill/SKILL.md:383-388]()

### Context and Tooling Architecture

The skill utilizes a stateful execution model. It uses the `memory` tool to track the current project (`drama_id`) and episode (`episode_id`), ensuring the user doesn't have to repeat IDs in every command.

**Agent Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant OpenClawAgent
    participant MemoryTool as "tools.json: memory"
    participant HTTPTool as "tools.json: http"
    participant Backend as "Express API"

    User->>OpenClawAgent: "Continue producing this episode"
    OpenClawAgent->>MemoryTool: get("local_drama_drama_id")
    MemoryTool-->>OpenClawAgent: Returns drama_id
    OpenClawAgent->>HTTPTool: POST /api/v1/episodes/:id/storyboards
    HTTPTool->>Backend: Trigger Storyboard Generation
    Backend-->>OpenClawAgent: Returns task_id
    OpenClawAgent->>User: "I've started generating storyboards for you."
```
Sources: [openclaw-skill/tools.json:1-11](), [openclaw-skill/SKILL.md:20-22]()

### Configuration Parameters
The skill requires specific configuration to communicate with the LocalMiniDrama instance:
*   **`base_url`**: The endpoint of the Node.js backend (default: `http://localhost:5679`) [openclaw-skill/skill.json:10-14]().
*   **`default_aspect_ratio`**: Default ratio for generated assets (e.g., `16:9`, `9:16`) [openclaw-skill/skill.json:15-19]().
*   **`default_video_duration`**: Default length for video clips (default: 5 seconds) [openclaw-skill/skill.json:20-24]().

### API Coverage and Capabilities
The skill provides 100% coverage for the core production pipeline, including:
1.  **Project Management**: CRUD operations for Dramas and Episodes [openclaw-skill/README.md:71-71]().
2.  **Asset Extraction**: AI-driven extraction of characters, scenes, and props from scripts [openclaw-skill/README.md:73-75]().
3.  **Generation**: Support for streaming script generation, image batching, and video polling [openclaw-skill/README.md:72-79]().
4.  **System Utilities**: Management of AI API keys, project export/import, and novel-to-script conversion [openclaw-skill/README.md:80-86]().

For detailed command lists, polling strategies, and installation methods, see **[Skill Configuration and API Coverage](#7.1)**.

Sources: [openclaw-skill/SKILL.md:1-25](), [openclaw-skill/skill.json:1-27](), [openclaw-skill/tools.json:1-13](), [openclaw-skill/README.md:67-87]()

---

