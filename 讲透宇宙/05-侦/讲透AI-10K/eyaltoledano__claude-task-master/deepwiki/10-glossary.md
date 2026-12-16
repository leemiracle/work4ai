<!-- source: DeepWiki mcp.deepwiki.com · repo eyaltoledano/claude-task-master · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/dev_workflow.mdc](.cursor/rules/dev_workflow.mdc)
- [.cursor/rules/taskmaster.mdc](.cursor/rules/taskmaster.mdc)
- [.github/scripts/sync-manifest-version.mjs](.github/scripts/sync-manifest-version.mjs)
- [.mcpbignore](.mcpbignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README-task-master.md](README-task-master.md)
- [README.md](README.md)
- [apps/cli/CHANGELOG.md](apps/cli/CHANGELOG.md)
- [apps/cli/src/commands/loop.command.spec.ts](apps/cli/src/commands/loop.command.spec.ts)
- [apps/cli/src/commands/loop.command.ts](apps/cli/src/commands/loop.command.ts)
- [apps/docs/CHANGELOG.md](apps/docs/CHANGELOG.md)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/extension/CHANGELOG.md](apps/extension/CHANGELOG.md)
- [apps/extension/package.json](apps/extension/package.json)
- [apps/mcp/CHANGELOG.md](apps/mcp/CHANGELOG.md)
- [icon.png](icon.png)
- [manifest.json](manifest.json)
- [mcp-server/src/core/direct-functions/models.js](mcp-server/src/core/direct-functions/models.js)
- [mcp-server/src/tools/models.js](mcp-server/src/tools/models.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/ai-sdk-provider-grok-cli/CHANGELOG.md](packages/ai-sdk-provider-grok-cli/CHANGELOG.md)
- [packages/build-config/CHANGELOG.md](packages/build-config/CHANGELOG.md)
- [packages/claude-code-plugin/CHANGELOG.md](packages/claude-code-plugin/CHANGELOG.md)
- [packages/claude-code-plugin/package.json](packages/claude-code-plugin/package.json)
- [packages/tm-core/CHANGELOG.md](packages/tm-core/CHANGELOG.md)
- [packages/tm-core/src/index.ts](packages/tm-core/src/index.ts)
- [packages/tm-core/src/modules/loop/index.ts](packages/tm-core/src/modules/loop/index.ts)
- [packages/tm-core/src/modules/loop/loop-domain.ts](packages/tm-core/src/modules/loop/loop-domain.ts)
- [packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap](packages/tm-core/src/modules/loop/presets/__snapshots__/presets.spec.ts.snap)
- [packages/tm-core/src/modules/loop/presets/default.ts](packages/tm-core/src/modules/loop/presets/default.ts)
- [packages/tm-core/src/modules/loop/presets/duplication.ts](packages/tm-core/src/modules/loop/presets/duplication.ts)
- [packages/tm-core/src/modules/loop/presets/entropy.ts](packages/tm-core/src/modules/loop/presets/entropy.ts)
- [packages/tm-core/src/modules/loop/presets/linting.ts](packages/tm-core/src/modules/loop/presets/linting.ts)
- [packages/tm-core/src/modules/loop/presets/test-coverage.ts](packages/tm-core/src/modules/loop/presets/test-coverage.ts)
- [packages/tm-core/src/modules/loop/services/loop.service.spec.ts](packages/tm-core/src/modules/loop/services/loop.service.spec.ts)
- [packages/tm-core/src/modules/loop/services/loop.service.ts](packages/tm-core/src/modules/loop/services/loop.service.ts)
- [packages/tm-core/src/modules/loop/types.ts](packages/tm-core/src/modules/loop/types.ts)
- [scripts/dev.js](scripts/dev.js)
- [scripts/init.js](scripts/init.js)
- [scripts/modules/ai-services-unified.js](scripts/modules/ai-services-unified.js)
- [scripts/modules/config-manager.js](scripts/modules/config-manager.js)
- [scripts/modules/supported-models.json](scripts/modules/supported-models.json)
- [scripts/modules/task-manager/is-task-dependent.js](scripts/modules/task-manager/is-task-dependent.js)
- [scripts/modules/task-manager/models.js](scripts/modules/task-manager/models.js)
- [scripts/modules/utils.js](scripts/modules/utils.js)
- [src/ai-providers/index.js](src/ai-providers/index.js)
- [taskmaster.mcpb](taskmaster.mcpb)
- [tests/unit/ai-services-unified.test.js](tests/unit/ai-services-unified.test.js)

</details>



This page provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used throughout the Task Master AI system.

## Core System Concepts

### Tagged Task List
A management system where tasks are organized under "tags" (similar to Git branches). This allows developers to maintain different sets of tasks for different features or experimental branches without mixing them.
*   **Implementation**: Tasks are stored in a keyed JSON object where each key is a tag name.
*   **Key Files**: `tasks.json` structure handled by `FileStorage` [[packages/tm-core/src/index.ts:50-50]]().
*   **Code Pointer**: `_readAvailableTags` in the AI service layer parses these keys [[scripts/modules/ai-services-unified.js:198-235]]().

### Solo Mode vs. Team Mode
The two primary operating models for the system:
*   **Solo Mode**: Local-first execution using file-based storage in the `.taskmaster` directory.
*   **Team Mode**: Cloud-synchronized execution using Hamster/Supabase for shared task state across teams.
*   **Code Pointer**: `AuthManager` handles session validation to determine if the system should suppress local config warnings (indicating API/Team mode) [[scripts/dev.js:42-51]]().

### MCP (Model Context Protocol)
An open protocol that enables AI models (like Claude) to safely interact with local tools and data. Task Master acts as an MCP server, exposing task management functions as "tools".
*   **Binary**: `task-master-mcp` [[package.json:9-9]]().
*   **Implementation**: Uses the `fastmcp` library [[package.json:100-100]]().

---

## Architectural Terms

### Provider Registry
A centralized registry pattern used to manage multiple AI service providers (Anthropic, OpenAI, Google, etc.). It allows the system to dynamically resolve which AI engine to use based on the user's configuration.
*   **Class**: `ProviderRegistry` [[scripts/modules/ai-services-unified.js:60-60]]().
*   **Registry Logic**: Checks a static `PROVIDERS` map before falling back to the dynamic registry [[scripts/modules/ai-services-unified.js:90-105]]().

### Loop System
An automated task execution engine that orchestrates AI agents through repetitive "loops" to solve complex problems, run tests, or perform linting fixes.
*   **Presets**: `default`, `test-coverage`, `linting`, `duplication`, `entropy` [[packages/tm-core/src/index.ts:161-161]]().
*   **Domain**: `LoopDomain` [[packages/tm-core/src/modules/loop/loop-domain.ts]]().

### Storage Abstraction
A layer that decouples the domain logic from the physical storage medium. It supports atomic operations to prevent data corruption during concurrent writes.
*   **Key Component**: `FileOperations` for atomic read-modify-write [[packages/tm-core/src/index.ts:53-53]]().
*   **Safety**: Implements `withFileLock` to prevent race conditions when multiple processes (e.g., CLI and VS Code) access the same file [[scripts/modules/utils.js:80-180]]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **PRD** | Product Requirements Document. Task Master can parse these to generate task lists. | `parse-prd` command |
| **TDD Workflow** | Test-Driven Development workflow phases (start, next, complete). | `TDDPhase` [[packages/tm-core/src/index.ts:129-129]]() |
| **Brief** | A high-level project description or "context" usually synced with Hamster. | `BriefsDomain` [[packages/tm-core/src/index.ts:185-185]]() |
| **MCPB** | MCP Bundle. A single-file distribution format for Claude Desktop. | `taskmaster.mcpb` |
| **Metadata** | User-defined JSON data stored in tasks, preserved during AI operations. | `metadata` field [[CHANGELOG.md:24-37]]() |

---

## Data Flow Diagrams

### AI Request Orchestration
The following diagram illustrates how a request for AI generation (e.g., expanding a task) flows from the CLI through the unified service layer to a specific provider.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Command: expand-task"]
        Prompt["AI Prompt (System + User)"]
    end

    subgraph "Code Entity Space"
        CLI["scripts/dev.js"]
        AIService["scripts/modules/ai-services-unified.js"]
        Config["scripts/modules/config-manager.js"]
        Registry["ProviderRegistry"]
        
        subgraph "Providers"
            Ant["AnthropicAIProvider"]
            OAI["OpenAIProvider"]
            Gem["GeminiCliProvider"]
        end
    end

    User --> CLI
    CLI --> AIService
    AIService --> Config : "getMainProvider()"
    AIService --> Registry : "_getProvider(name)"
    Registry --> Ant
    Registry --> OAI
    Registry --> Gem
    Ant --> Prompt
```
**Sources**: [scripts/modules/ai-services-unified.js:90-105](), [scripts/modules/config-manager.js:18-20](), [scripts/dev.js:54-57]()

### Storage Concurrency & Locking
This diagram shows the "Code Entity Space" interaction for ensuring data integrity during concurrent task updates.

```mermaid
sequenceDiagram
    participant CLI as "tm-cli (Process A)"
    participant Ext as "VS Code Extension (Process B)"
    participant Lock as "tasks.json.lock"
    participant File as "tasks.json"

    Note over CLI, Ext: Both attempt to update status
    CLI->>Lock: withFileLock (writeFile 'wx')
    Lock-->>CLI: Success (Acquired)
    Ext->>Lock: withFileLock (writeFile 'wx')
    Lock-->>Ext: EEXIST (Wait & Retry)
    
    CLI->>File: FileOperations.modifyJSON()
    File-->>CLI: Updated
    CLI->>Lock: unlink()
    
    Ext->>Lock: withFileLock (Retry)
    Lock-->>Ext: Success (Acquired)
    Ext->>File: FileOperations.modifyJSON()
    File-->>Ext: Updated
    Ext->>Lock: unlink()
```
**Sources**: [scripts/modules/utils.js:80-180](), [packages/tm-core/src/index.ts:53-53](), [CHANGELOG.md:92-99]()

---

## Key Files & Locations

*   **`.taskmaster/config.json`**: Main project configuration including model roles [[scripts/modules/config-manager.js:136-137]]().
*   **`.taskmaster/state.json`**: Tracks the `currentTag` and branch mappings [[scripts/init.js:217-231]]().
*   **`packages/tm-core`**: The engine containing the primary logic for tasks, auth, and workflows [[packages/tm-core/src/index.ts:1-29]]().
*   **`scripts/modules/supported-models.json`**: Source of truth for model IDs, token limits, and SWE scores [[scripts/modules/supported-models.json:1-314]]().

**Sources**: [package.json:1-179](), [scripts/init.js:43-55](), [scripts/modules/config-manager.js:26-70](), [packages/tm-core/src/index.ts:1-260]()