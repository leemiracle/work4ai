<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillX · page 8 Skill Knowledge Base: skillx_db · fetched 2026-11-22 -->

# Skill Knowledge Base: skillx_db

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json](skillx_db/appworld/vanilla-iter1/func_atomic_skills.json)
- [skillx_db/appworld/vanilla-iter1/plan.json](skillx_db/appworld/vanilla-iter1/plan.json)
- [skillx_db/appworld/vanilla-iter2/func_atomic_skills.json](skillx_db/appworld/vanilla-iter2/func_atomic_skills.json)
- [skillx_db/appworld/vanilla-iter2/plan.json](skillx_db/appworld/vanilla-iter2/plan.json)
- [skillx_db/appworld/vanilla-iter3/func_atomic_skills.json](skillx_db/appworld/vanilla-iter3/func_atomic_skills.json)
- [skillx_db/appworld/vanilla-iter3/plan.json](skillx_db/appworld/vanilla-iter3/plan.json)

</details>



The `skillx_db/` directory serves as the persistent storage for the SkillX Knowledge Base (KB). It contains the structured output of the extraction, refinement, and expansion pipelines across multiple iterations. This database acts as the "memory" of the system, allowing agents to reuse complex logic and high-level plans derived from previous successful trajectories.

## Iteration Structure

The KB is organized by benchmark (e.g., `appworld`, `tau-bench`, `bfcl`) and further subdivided into iteration epochs. This structure allows for tracking the evolution of skills and plans as the agent gains more experience.

*   **`vanilla-iter1/`**: The initial KB generated from the first pass of successful trajectories.
*   **`vanilla-iter2/`**: An evolved KB incorporating refined skills and potentially new skills discovered through exploratory expansion.
*   **`vanilla-iter3/`**: The most mature version of the KB, typically featuring more generalized and consolidated skills.

### KB Evolution Overview
The following diagram illustrates how data flows from the code-based API space into the structured Knowledge Base across iterations.

**Knowledge Base Evolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task: 'Find oldest song'"]
    end

    subgraph "SkillX Pipeline"
        Traj["Agent Trajectories"]
        Ext["Extraction Pipeline"]
        Ref["Refinement Pipeline"]
    end

    subgraph "skillx_db Entity Space"
        Iter1["vanilla-iter1/"]
        Iter2["vanilla-iter2/"]
        Iter3["vanilla-iter3/"]
        
        P1["plan.json (Step-by-step)"]
        S1["func_atomic_skills.json (Python Code)"]
    end

    Task --> Traj
    Traj --> Ext
    Ext --> Iter1
    Iter1 --> Ref
    Ref --> Iter2
    Iter2 --> Iter3
    
    Iter1 --> P1
    Iter1 --> S1
```
**Sources:** [skillx_db/appworld/vanilla-iter1/plan.json:1-13](), [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:1-14]()

---

## Plan Library: `plan.json`

The `plan.json` file maps natural language task descriptions to high-level execution strategies. Each entry provides a sequence of steps that describe how to solve a specific problem using the available API tools.

For details, see [Plan Library Format and Content](#8.1).

### Key Characteristics
*   **Task Mapping**: Direct association between a task string and a commented multi-step plan [skillx_db/appworld/vanilla-iter1/plan.json:4-12]().
*   **API Anchoring**: Each step explicitly mentions the "Key APIs used", such as `apis.spotify.login` or `apis.phone.search_contacts` [skillx_db/appworld/vanilla-iter1/plan.json:8-10]().
*   **Logic Encapsulation**: Plans handle cross-app data flow, such as retrieving a roommate's email from the `phone` app to filter transactions in the `venmo` app [skillx_db/appworld/vanilla-iter1/plan.json:10]().

**Sources:** [skillx_db/appworld/vanilla-iter1/plan.json:1-13]()

---

## Skills Library: `func_atomic_skills.json`

The `func_atomic_skills.json` file contains the actual executable code blocks (skills) and their documentation. These skills are more granular than plans and represent reusable logic units.

For details, see [Functional and Atomic Skills Library Format and Content](#8.2).

### Skill Components
Every skill in the library follows a standardized 5-key schema:
1.  **`name`**: A descriptive identifier (e.g., `"spotify find oldest song by release date"`) [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:5]().
2.  **`document`**: Detailed docstring explaining parameters, outputs, and requirements like session variables [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:6]().
3.  **`content`**: The executable Python code that implements the logic [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:7]().
4.  **`tools`**: A list of the underlying API tools called by the skill [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:8-10]().
5.  **`metadata`**: Includes `filter_result` and `embedding_text` used for retrieval [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:12-13]().

### Common Patterns
The skills library captures complex interaction patterns that are frequently reused:
*   **Pagination**: Skills like `spotify get songs in liked albums` encapsulate `while True` loops to exhaustively fetch paged API results [skillx_db/appworld/vanilla-iter2/func_atomic_skills.json:7]().
*   **Fetch-Filter-Act**: Logic that retrieves data (e.g., `apis.file_system.show_directory`), filters it locally, and returns a refined list [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:20]().

**Mapping: Natural Language to Code Entity Space**
```mermaid
classDiagram
    class UserTask {
        "Find oldest song"
    }
    class PlanEntry {
        "step 6: Identify oldest"
        "key APIs: apis.spotify.show_song"
    }
    class SkillEntity {
        name: "spotify find oldest song"
        content: "for song_id in song_ids: ..."
        tools: ["apis.spotify.show_song"]
    }
    class API_Tool {
        apis.spotify.show_song(song_id)
    }

    UserTask --> PlanEntry : "Mapped in plan.json"
    PlanEntry --> SkillEntity : "Logic abstracted into"
    SkillEntity --> API_Tool : "Invokes"
```
**Sources:** [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:2-11](), [skillx_db/appworld/vanilla-iter1/plan.json:12]()

---

## Cross-Iteration Improvements

As the pipeline moves from `iter1` to `iter3`, the Knowledge Base demonstrates several types of growth:

| Feature | Iteration 1 | Iteration 3 |
| :--- | :--- | :--- |
| **Generality** | Specific to simple tasks. | Generalized to handle complex constraints (e.g., `upgrade_only` policies) [skillx_db/appworld/vanilla-iter3/plan.json:6](). |
| **Robustness** | Basic error handling. | Includes "No songs found" fallbacks and case-insensitive matching [skillx_db/appworld/vanilla-iter3/func_atomic_skills.json:7, 19](). |
| **Complexity** | Single-app focus. | Multi-app workflows (e.g., Spotify backup to FileSystem + Account termination) [skillx_db/appworld/vanilla-iter3/plan.json:11](). |

**Sources:** [skillx_db/appworld/vanilla-iter1/plan.json:1-13](), [skillx_db/appworld/vanilla-iter3/plan.json:1-11](), [skillx_db/appworld/vanilla-iter3/func_atomic_skills.json:1-20]()

---

