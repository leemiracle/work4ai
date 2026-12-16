<!-- source: DeepWiki mcp.deepwiki.com · repo alfredxw/denova · page 10 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- AGENTS.md
- CHANGELOG.md
- README.en.md
- README.md
- config.toml
- config/config.go
- config/settings.go
- config/settings_test.go
- docs/tests/large-change-regression-checklist.md
- internal/api/handlers/handler_interactive.go
- internal/api/handlers/handler_skills.go
- internal/api/routes.go
- internal/app/app.go
- internal/app/chat_app_service.go
- internal/app/interactive_app_service.go
- internal/app/version_summary.go
- internal/book/versions/auto.go
- internal/book/versions/create.go
- internal/book/versions/diff.go
- internal/book/versions/files.go
- internal/book/versions/git_store.go
- internal/book/versions/history.go
- internal/book/versions/service_test.go
- internal/book/versions/status.go
- internal/book/versions/types.go
- internal/i18n/i18n.go
- internal/interactive/director_modules.go
- internal/interactive/director_modules_test.go
- internal/interactive/story.go
- internal/interactive/story_test.go
- internal/interactive/story_types.go
- npm/package.json
- web/package.json
- web/src/components/Chat/AgentMessageList.test.tsx
- web/src/components/Chat/AgentMessageList.tsx
- web/src/components/Chat/AgentPanel.test.tsx
- web/src/components/Chat/AgentPanel.tsx
- web/src/components/Chat/InputArea.test.tsx
- web/src/components/Chat/InputArea.tsx
- web/src/components/Chat/MessageItem.test.tsx
- web/src/components/Chat/MessageItem.tsx
- web/src/components/Chat/MessageList.tsx
- web/src/components/Chat/composer-token-input.tsx
- web/src/components/Chat/message-tool.tsx
- web/src/features/agents/AgentsView.tsx
- web/src/features/changes/agent/AgentChangeSummaryCard.test.ts
- web/src/features/changes/agent/AgentChangeSummaryCard.tsx
- web/src/features/interactive/api.ts
- web/src/features/interactive/components/BranchTimeline.test.tsx
- web/src/features/interactive/components/BranchTimeline.tsx
- web/src/features/interactive/components/InteractiveLayout.test.tsx
- web/src/features/interactive/components/InteractiveLayout.tsx
- web/src/features/interactive/components/SettingPanel.test.tsx
- web/src/features/interactive/components/SettingPanel.tsx
- web/src/features/interactive/components/StoryStage.test.tsx
- web/src/features/interactive/components/StoryStage.tsx
- web/src/features/interactive/components/preset-config/PresetConfigSectionEditor.tsx
- web/src/features/interactive/components/preset-config/visual-editors.tsx
- web/src/features/interactive/components/story-director/ModuleConsole.tsx
- web/src/features/interactive/components/story-director/StoryDirectorEditor.tsx
- web/src/features/interactive/components/story-director/constants.ts
- web/src/features/interactive/components/story-director/utils.ts
- web/src/features/interactive/types.ts
- web/src/features/settings/SettingsView.tsx
- web/src/features/settings/types.ts
- web/src/features/skills/SkillsView.test.tsx
- web/src/features/skills/SkillsView.tsx
- web/src/features/trajectory/TrajectoryContentInspector.tsx
- web/src/features/trajectory/TrajectoryContentLedger.tsx
- web/src/features/trajectory/TrajectoryConversationRows.tsx
- web/src/features/trajectory/TrajectoryInspector.tsx
- web/src/features/trajectory/TrajectoryLedger.tsx
- web/src/features/trajectory/TrajectoryPage.test.tsx
- web/src/features/trajectory/TrajectoryPage.tsx
- web/src/features/trajectory/TrajectoryTimeline.tsx
- web/src/features/trajectory/TrajectoryTraceWorkspace.tsx
- web/src/features/trajectory/trajectory-content-types.ts
- web/src/features/trajectory/trajectory-content.ts
- web/src/i18n/locales/en-US/chat.ts
- web/src/i18n/locales/en-US/settingPanel.ts
- web/src/i18n/locales/en-US/settings.ts
- web/src/i18n/locales/en-US/skills.ts
- web/src/i18n/locales/en-US/storyStage.ts
- web/src/i18n/locales/en-US/trajectory.ts
- web/src/i18n/locales/zh-CN/chat.ts
- web/src/i18n/locales/zh-CN/settingPanel.ts
- web/src/i18n/locales/zh-CN/settings.ts
- web/src/i18n/locales/zh-CN/skills.ts
- web/src/i18n/locales/zh-CN/storyStage.ts
- web/src/i18n/locales/zh-CN/trajectory.ts
- web/src/index.css
- web/src/lib/api-client/skills.ts

</details>



This page provides definitions and technical context for the core concepts, jargon, and domain-specific terms used throughout the Denova codebase.

## Core Concepts & Jargon

### Project & Workspace
A **Project** is the primary organizational unit in Denova, representing a novel or a specific creative work. It maps to a physical directory on the user's filesystem [CHANGELOG.md:17-18](). The **Workspace** refers to the active environment where the user interacts with a project, including open tabs, agent sessions, and the file tree.
*   **Implementation**: Project-scoped requests are handled via the `ProjectScopeMiddleware` in the backend [internal/api/routes.go:41-41]().
*   **Key File**: `.denova/config.toml` inside the project directory stores project-specific overrides [config.toml:1-5]().

### Agent & Session
An **Agent** is a provider-neutral execution entity capable of calling tools and interacting with LLMs [README.md:57-57](). A **Session** is a single conversation instance within an agent's scope, persisting history and settings like `thinking_level` [CHANGELOG.md:19-20]().
*   **Code Pointers**: `AgentUIMessage` [web/src/lib/agent-ui.ts:1-10]() defines the wire format; `AgentChatPane` [web/src/components/Chat/AgentChatPane.tsx:1-37]() manages the UI lifecycle.

### Skill
A **Skill** is a packaged set of instructions, tools, or sub-agent workflows that extend an agent's capabilities [README.md:6-6](). Skills can be installed from local directories, ZIP files, or remote GitHub repositories [internal/api/routes.go:84-89]().
*   **Storage**: Located in the `skills` directory, configurable via `DENOVA_SKILLS_DIR` [README.md:142-142]().

### Turn (Interactive Mode)
In **Game Mode**, a **Turn** represents a single exchange between the player and the Story Director. Unlike standard chat messages, turns are versioned and can branch [CHANGELOG.md:33-34]().
*   **Implementation**: `switchInteractiveTurnVersion` and `updateInteractiveTurnNarrative` manage the state of a specific turn [web/src/features/interactive/api.ts:21-21]().

### Story Director
The **Story Director** is a specialized agent responsible for maintaining narrative coherence, managing world rules, and responding to player choices in Game Mode [README.md:70-70]().
*   **Configuration**: Directors are composed of Narrative Styles, Event Packages, and TRPG Checks [README.md:72-72]().

---

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **SSE** | Server-Sent Events | Used for streaming LLM responses and agent activity to the frontend [internal/api/routes.go:114-114](). |
| **PTY** | Pseudo-Terminal | Used by the embedded terminal to manage shell processes [CHANGELOG.md:59-60](). |
| **GFM** | GitHub Flavored Markdown | The standard used for rendering assistant messages [web/src/components/Chat/MessageItem.test.tsx:114-114](). |
| **TTFT** | Time To First Token | A performance metric tracked in the Trajectory Inspector. |
| **TOML** | Tom's Obvious Minimal Language | The format used for `config.toml` settings [config/settings.go:13-13](). |

---

## Data Flow Diagrams

### Natural Language to Code Entity Mapping: Agent Execution
This diagram illustrates how a user's natural language prompt is transformed into code entities and executed by the Agent system.

```mermaid
graph TD
    UserPrompt["'Write a scene...' (User Prompt)"] --> |"POST /api/projects/:id/agent-chat/runs"| RunHandler["HandleAgentChatRun (internal/api/handlers)"]
    RunHandler --> |"Initiates"| Session["AgentSession (internal/app/chat_app_service.go)"]
    Session --> |"Context Assembly"| ContextAssembler["ContextAssembler (agent/context)"]
    ContextAssembler --> |"Injects AGENTS.md"| Instructions["Project Instructions (AGENTS.md)"]
    Session --> |"LLM Call"| ProviderAdapter["ProviderAdapter (agent/providers)"]
    ProviderAdapter --> |"Tool Call"| ToolRegistry["ToolRegistry (agent/tools)"]
    ToolRegistry --> |"Execution"| WriteTool["WriteFileTool (agent/tools/fs)"]
    WriteTool --> |"Result"| SSE["SSE Stream (AgentUIMessage)"]
    SSE --> |"Render"| MessageItem["MessageItem.tsx"]
```
**Sources**: [internal/api/routes.go:112-114](), [web/src/components/Chat/MessageItem.tsx:60-60](), [CHANGELOG.md:23-24]().

### Natural Language to Code Entity Mapping: Interactive Story Turn
This diagram shows how a player's action in Game Mode triggers the Story Director pipeline.

```mermaid
graph LR
    PlayerAction["'I draw my sword.'"] --> |"runInteractiveDirector"| DirectorAPI["api.ts: runInteractiveDirector"]
    DirectorAPI --> |"POST /interactive/director/run"| DirectorHandler["HandleInteractiveDirectorRun"]
    DirectorHandler --> |"Load State"| StoryStateLedger["StoryStateLedger (internal/interactive)"]
    DirectorHandler --> |"Apply Rules"| RuleSystem["RuleSystem (internal/interactive)"]
    RuleSystem --> |"Narrative Generation"| NarrativeStyle["NarrativeStyle (features/interactive/narrative-style.ts)"]
    NarrativeStyle --> |"Stream Turn"| StoryStage["StoryStage.tsx"]
    StoryStage --> |"Accumulate"| LiveAccumulator["useLiveMessageAccumulator.ts"]
    LiveAccumulator --> |"Update UI"| TurnNavigator["TurnNavigator.tsx"]
```
**Sources**: [web/src/features/interactive/api.ts:21-21](), [web/src/features/interactive/components/StoryStage.tsx:40-45](), [README.md:72-72]().

---

## Domain Concepts Table

| Term | Code Entity / Pointer | Description |
| :--- | :--- | :--- |
| **Thinking Level** | `thinking_level` [web/src/features/settings/types.ts:225-225]() | Controls the reasoning intensity of models (e.g., DeepSeek R1). |
| **Actor State** | `ActorState` [internal/interactive/story_types.go]() | The data structure tracking character attributes, resources, and relationships in Game Mode. |
| **Change Group** | `WorkspaceChangeGroup` [internal/api/routes.go:67-68]() | A logical grouping of file changes made by an agent, used for review and undo. |
| **Lore Item** | `LoreItem` [internal/api/routes.go:52-55]() | A structured entry in the Lore Library (Character, Location, Rule). |
| **Trajectory** | `AgentRunTrace` [internal/api/routes.go:100-102]() | A detailed log of an agent's execution, including LLM prompts, tool calls, and latencies. |
| **Narrative Style** | `NarrativeStyle` [web/src/features/interactive/narrative-style.ts:9-9]() | Presets that define prose style, tone, and specific prompt slots for the Director. |

---

## Implementation Details: Layered Settings

Denova uses a layered configuration system to resolve the final value of any setting. The hierarchy is:
1.  **Default**: Hardcoded in the application.
2.  **Global**: Found in the system-wide `config.toml`.
3.  **User**: Saved in the user's profile (browser local storage or user-level config).
4.  **Workspace**: Found in the project's `.denova/config.toml` [config.toml:1-5]().
5.  **Environment**: OS environment variables starting with `DENOVA_` [README.md:150-154]().

### Settings Data Flow
```mermaid
graph TD
    Start["Request Setting X"] --> Env["Check Environment Variable"]
    Env -- "Not Found" --> WS["Check Workspace (.denova/config.toml)"]
    WS -- "Not Found" --> User["Check User Settings"]
    User -- "Not Found" --> Global["Check Global config.toml"]
    Global -- "Not Found" --> Default["Use Internal Default"]
    
    Env -- "Found" --> Final["Apply Value"]
    WS -- "Found" --> Final
    User -- "Found" --> Final
    Global -- "Found" --> Final
    Default -- "Found" --> Final
```
**Sources**: [config/settings.go:22-22](), [README.md:150-154](), [web/src/features/settings/use-layered-settings-draft.ts]().