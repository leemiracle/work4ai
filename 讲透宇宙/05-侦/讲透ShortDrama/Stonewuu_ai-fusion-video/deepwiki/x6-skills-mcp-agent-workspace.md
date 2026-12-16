<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · extra page Skills, MCP & Agent Workspace · fetched 2026-11-12 -->

# Skills, MCP & Agent Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ai-fusion-video-web/app/(dashboard)/settings/agents/_components/mcp-servers-section.tsx/settings/agents/_components/mcp-servers-section.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills-section.tsx/settings/agents/_components/skills-section.tsx)
- ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills/skill-import-dialog.tsx/settings/agents/_components/skills/skill-import-dialog.tsx)
- ai-fusion-video-web/lib/api/agent-config.ts
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/vo/AgentSkillImportReqVO.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/AgentConversationService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/controller/ai/AgentConfigurationControllerSkillImportTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillDirectoryTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillServiceTests.java
- ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStoreTransactionTests.java

</details>



## Purpose and Scope
This page details the implementation of AgentScope extension mechanisms within `ai-fusion-video`, covering the agent workspace persistence layer (`AgentWorkspaceBaseStore`), the skill repository service (`AgentUserSkillService`), bulk package import verification (`AgentSkillImportService`), Model Context Protocol (MCP) server integration (`AgentMcpServerService`), and the corresponding Next.js administration settings UI.

---

## 1. Agent Workspace Base Store & Filesystem Persistence
The agent durable execution harness interacts with a remote filesystem abstraction provided by AgentScope. In `ai-fusion-video`, this is backed by `AgentWorkspaceBaseStore`, which implements the AgentScope `BaseStore` interface (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java:23-88]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentWorkspaceStorageRequest"] --> B["AgentWorkspaceBaseStore"]
    end
    subgraph "CodeEntitySpace"
        B --> C["AgentWorkspaceEntryMapper"]
        B --> D["AgentWorkspacePayloadService"]
        C --> E["afv_agent_workspace_entry"]
        D --> F["WorkspacePayloadStore"]
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for Workspace Base Store.*

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java:21-88]()`

### Implementation Details
- **Namespace Routing**: Namespaces map to user or agent specific partitions, such as user skill directories (`[ai-fusion-video/src/test/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillServiceTests.java:56-57]()`).
- **SHA-256 Hashing**: `AgentWorkspaceBaseStore` computes SHA-256 hashes of namespace keys and item keys to index entries efficiently in MySQL via `AgentWorkspaceEntryMapper` (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java:62-67]()`).
- **Optimistic Concurrency**: `putIfVersion` enables version-guarded writes to prevent race conditions during concurrent agent tool execution (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java:47-53]()`).

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/workspace/AgentWorkspaceBaseStore.java:23-162]()`

---

## 2. Agent Skill Repository & SKILL.md Format
User-defined and classpath skills provide agents with structural execution guidelines. Skills are authored in Markdown with YAML frontmatter following the `SKILL.md` standard.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SkillMarkdownDocument"] --> B["AgentUserSkillService"]
    end
    subgraph "CodeEntitySpace"
        B --> C["MarkdownSkillParser"]
        B --> D["SkillUtil"]
        B --> E["AgentWorkspaceBaseStore"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Skill Processing and Parsing Pipeline.*

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java:33-70]()`

### Core Capabilities
- **Validation Rules**: `AgentUserSkillService` enforces a maximum description length of 1024 characters, content limits up to 256 KB, and a cap of 64 skills per user (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java:37-40]()`).
- **Metadata Management**: Beside `SKILL.md`, display names are persisted using auxiliary `.fusion-skill.json` metadata files inside the workspace directory (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java:41-41]()`).
- **Caching**: The skill catalog is cached using Spring Cache (`@Cacheable(value = "agentUserSkillCatalog", key = "#userId")`), evicted upon save or delete operations (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java:72-91]()`).

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentUserSkillService.java:33-149]()`

---

## 3. Agent Skill Import & Validation Service
The `AgentSkillImportService` enables importing multiple skills packaged in ZIP archives or folder trees (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java:38-73]()`).

### Preview and Execution Flow
1. **Inspection**: Traverses uploaded files, checks path lengths, verifies package size constraints (30MB limit), and parses YAML frontmatter in `SKILL.md` (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java:42-43]()`).
2. **Candidate Mapping**: Returns an `ImportPreview` object containing validation status, warnings, errors, and recommended actions (`CREATE`, `REPLACE`, `SKIP`) (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java:55-73]()`).
3. **Execution**: Validates user selections against limits and replaces or creates skill directories transactionally (`[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java:75-162]()`).

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/service/ai/agentscope/skill/AgentSkillImportService.java:38-162]()`, `[ai-fusion-video/src/test/java/com/stonewu/fusion/controller/ai/AgentConfigurationControllerSkillImportTests.java:44-90]()`

---

## 4. MCP Server Registry & Runtime Integration
Model Context Protocol (MCP) servers allow agents to dynamically invoke remote tools over HTTP or Server-Sent Events (SSE).

- **`AgentMcpServerService`**: Manages entity persistence, connection configurations, header injection, and query parameters for remote MCP providers (`[ai-fusion-video-web/lib/api/agent-config.ts:126-141]()`).
- **Runtime Registry**: `AgentUserMcpRuntimeRegistry` coordinates active server runtimes and exposes discovered tools to agent execution contexts (`[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java:18-18]()`).
- **Endpoints**: Exposed through `AgentConfigurationController` at `/api/ai/agent-config/mcp`, supporting server creation, deletion, and connection testing (`[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java:54-62]()`).

Sources: `[ai-fusion-video/src/main/java/com/stonewu/fusion/controller/ai/AgentConfigurationController.java:50-63]()`, `[ai-fusion-video-web/lib/api/agent-config.ts:126-220]()`

---

## 5. Frontend Settings UI (Skills & MCP)
The Next.js settings panel under `/settings/agents` provides administrative and user interfaces for configuring skills and MCP servers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentsSettingsPage"] --> B["SkillsSection"]
        A --> C["McpServersSection"]
    end
    subgraph "CodeEntitySpace"
        B --> D["SkillImportDialog"]
        B --> E["agentConfigApi.saveSkill"]
        C --> F["agentConfigApi.saveMcpServer"]
        E --> G["AgentConfigurationController"]
        F --> G
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: Frontend Settings UI Interaction with Backend Controllers.*

Sources: `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills-section.tsx:31-108]()`, `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/mcp-servers-section.tsx:95-203]()`

### Components
- **`SkillsSection`**: Lists user skills, supports inline editing, deletion, and triggers the `SkillImportDialog` for batch archive uploads (`[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills-section.tsx:31-151]()`, `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills/skill-import-dialog.tsx:62-115]()`).
- **`McpServersSection`**: Manages transport options (`http` vs `sse`), timeout configuration, custom HTTP headers, query parameters, and manual connection testing (`[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/mcp-servers-section.tsx:40-171]()`).
- **`agentConfigApi`**: Axios client wrapper managing API endpoints for workspaces, skills, imports, and MCP registries (`[ai-fusion-video-web/lib/api/agent-config.ts:154-220]()`).

Sources: `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/skills-section.tsx:31-223]()`, `[ai-fusion-video-web/app/(dashboard)/settings/agents/_components/mcp-servers-section.tsx:95-362]()`, `[ai-fusion-video-web/lib/api/agent-config.ts:1-220]()`

---

