<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 8 Skill System · fetched 2026-11-12 -->

# Skill System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/skill_api.go
- docs/experience/filepath-join-embedfs-windows.md
- docs/feat/v1.4.0/refactor-plan/00-conventions.md
- docs/feat/v1.4.0/refactor-plan/03-novel-template.md
- docs/feat/v1.4.0/refactor-plan/07-localstorage-persist.md
- docs/feat/v1.4.0/update-semantics-refactor.md
- frontend/src/components/content/SkillPreview.tsx
- frontend/src/components/content/types.ts
- frontend/src/components/novel/useNovelStore.ts
- frontend/src/components/skill/SkillEditForm.tsx
- frontend/src/components/skill/SkillList.test.tsx
- frontend/src/components/skill/SkillList.tsx
- frontend/src/components/skill/SkillMarketplace.tsx
- frontend/src/components/skill/useDeleteSkill.ts
- frontend/src/components/skill/useInstallRemoteSkill.ts
- frontend/src/components/skill/useRemoteSkillContent.ts
- frontend/src/components/skill/useRemoteSkills.ts
- frontend/src/components/skill/useSkills.ts
- frontend/src/utils/wailsResult.test.ts
- frontend/src/utils/wailsResult.ts
- internal/skill/builtin.go
- internal/skill/parse.go
- internal/skill/store.go
- internal/skill/types.go

</details>



The **Skill System** in Goink provides a framework for defining and invoking writing methodologies, templates, and style guides. Skills are essentially Markdown files with YAML frontmatter that define how the AI agent should behave or what templates it should follow during the writing process.

The system uses a hierarchical resolution strategy (Novel > User > Built-in) and supports different execution modes, ranging from manual command-based invocation to automatic context injection.

## High-Level Architecture

The skill system bridges the gap between static writing templates and active AI agent context. Skills are stored as `.md` files in specific directories and managed by a centralized Go `Store`.

### Code Entity Mapping

| System Concept | Code Identifier | File Path |
| :--- | :--- | :--- |
| **Skill Metadata** | `skill.SkillMeta` | [internal/skill/types.go:34-45]() |
| **Skill Store** | `skill.Store` | [internal/skill/store.go:12-18]() |
| **Wails API** | `app.ListSkills` | [app/skill_api.go:24-29]() |
| **Frontend Hook** | `useSkills` | [frontend/src/components/skill/useSkills.ts:1-20]() |
| **Marketplace UI** | `SkillMarketplace` | [frontend/src/components/skill/SkillMarketplace.tsx:100-105]() |

### Skill Resolution Flow
This diagram illustrates how a skill request is resolved across the three-layer priority stack.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["User/Agent requests 'Writer' skill"]
    end

    subgraph "Code Entity Space"
    B["skill.Store.Get(novelID, 'Writer')"]
    C{"Check novel-level"}
    D["Load from novel dir"]
    E{"Check user-level"}
    F["Load from ~/.goink/skills/"]
    G{"Check builtin-level"}
    H["Load from embed.FS"]
    I["Return Skill Content"]
    end

    A --> B
    B --> C
    C -- "Found" --> D --> I
    C -- "Not Found" --> E
    E -- "Found" --> F --> I
    E -- "Not Found" --> G
    G -- "Found" --> H --> I
    G -- "Not Found" --> J["Error: Not Found"]
```
Sources: [internal/skill/store.go:40-56](), [internal/skill/store.go:71-97]()

## Skill Definition & Resolution

Skills are defined using Markdown files. The behavior of a skill is determined by its **Mode** defined in the YAML frontmatter:
*   **Auto**: Automatically injected into the AI agent's catalog.
*   **Manual**: Only invoked when explicitly called by a command.
*   **Always**: Permanently active in the agent's system prompt.

The system resolves skills using a priority stack:
1.  **Novel**: Specific to a project (stored in the novel's git repo).
2.  **User**: Global to the user (stored in `~/.goink/skills/`).
3.  **Built-in**: Bundled with the application.

For technical details on frontmatter fields, hot-reloading, and the resolution logic, see **[Skill Definition & Resolution](#8.1)**.

Sources: [internal/skill/store.go:39-56](), [internal/skill/types.go:15-22](), [frontend/src/components/skill/SkillList.tsx:23-34]()

## Skill Marketplace & Remote Skills

Goink includes a built-in **Marketplace** that allows users to browse and install skills from a remote GitHub repository. The marketplace supports:
*   **Remote Discovery**: Searching and filtering skills via the `githubapi` client.
*   **Version Management**: Detecting updates for already installed skills.
*   **Installation**: Downloading remote `.md` files into either the `User` or `Novel` layer.

The frontend uses `TanStack Query` to manage remote list caching and `useMutation` for the installation flow.

For details on the remote service architecture and the installation workflow, see **[Skill Marketplace & Remote Skills](#8.2)**.

Sources: [app/skill_api.go:109-131](), [frontend/src/components/skill/SkillMarketplace.tsx:148-159](), [frontend/src/components/skill/useInstallRemoteSkill.ts:1-20]()

## Management UI

The skill management interface allows users to create, edit, and delete skills. It integrates with the standard Goink **Approval Workflow** for file-based changes.

### Management Components
| Component | Responsibility |
| :--- | :--- |
| `SkillList` | Displays grouped skills (Novel/User/Builtin) and handles search. |
| `SkillEditForm` | Provides a YAML + Markdown editor for skill modification. |
| `useDeleteSkill` | Mutation to remove skill files and invalidate the local cache. |

### Data Flow: Deleting a Skill
```mermaid
sequenceDiagram
    participant UI as SkillList.tsx
    participant Hook as useDeleteSkill.ts
    participant Backend as app.DeleteSkill
    participant Disk as OS File System

    UI->>Hook: mutate({novel_id, name, source})
    Hook->>Backend: DeleteSkill(DeleteSkillInput)
    Backend->>Disk: os.Remove(filePath)
    Disk-->>Backend: Success
    Backend-->>Hook: nil
    Hook->>Hook: queryClient.invalidateQueries(["skills", novelId])
    Hook-->>UI: Refresh List
```
Sources: [frontend/src/components/skill/SkillList.tsx:83-96](), [frontend/src/components/skill/useDeleteSkill.ts:13-21](), [app/skill_api.go:39-95]()

---

